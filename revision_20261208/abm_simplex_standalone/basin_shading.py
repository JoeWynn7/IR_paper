"""Smooth shading of the cooperative basin on a simplex.

The basin classes are known at the points of a triangular lattice (spacing 1/M). Filling them with
`tricontourf` puts the boundary half-way between lattice points, which gives a staircase. Here the
boundary is located instead on every lattice edge whose two end points belong to different classes,
by bisection along that edge (each bisection step integrates the replicator dynamics from the mid
point with the same engine and rule as the lattice), and each lattice triangle is then filled up to
those crossing points ("marching triangles"). With 5 bisection steps the boundary is placed to within
1/(M 2^5) along each edge, i.e. 5e-4 for M = 60.

Lattice point (i, j) has frequencies (ALLC, ALLD, DISC) = (i/M, j/M, 1 - (i+j)/M), in the order of
`simplex_lattice` of the Figure 3 notebook.
"""
import numpy as np

SQRT3 = np.sqrt(3.0)


def lattice_index(M):
    index, k = {}, 0
    for i in range(M + 1):
        for j in range(M + 1 - i):
            index[(i, j)] = k
            k += 1
    return index


def lattice_triangles(M):
    """Index triples of all up and down triangles of the lattice."""
    idx = lattice_index(M)
    tri = []
    for i in range(M + 1):
        for j in range(M + 1 - i):
            if i + j + 1 <= M:
                tri.append((idx[(i, j)], idx[(i + 1, j)], idx[(i, j + 1)]))
            if i + j + 2 <= M:
                tri.append((idx[(i + 1, j)], idx[(i + 1, j + 1)], idx[(i, j + 1)]))
    return np.array(tri)


def mixed_edges(triangles, cls):
    edges = set()
    for a, b, c in triangles:
        for u, v in ((a, b), (b, c), (c, a)):
            if cls[u] != cls[v]:
                edges.add((min(u, v), max(u, v)))
    return np.array(sorted(edges), dtype=int).reshape(-1, 2)


def _inside(points, eps=1e-3):
    """Move points lying on the simplex boundary slightly inwards: the basin is a property of
    compositions with all three strategies present (on the boundary the dynamics are those of an edge)."""
    on_edge = points.min(axis=1) < 1e-12
    points = points.copy()
    points[on_edge] = (1 - eps) * points[on_edge] + eps / 3
    return points


def refine_crossings(classify, lattice, cls, M, n_bisect=5):
    """Crossing point of the basin boundary on every mixed lattice edge.

    classify(F) -> boolean array (True = cooperative) for compositions F (n x 3).
    Returns (edges, points): edges as index pairs (u, v) with u < v, points as compositions.
    """
    triangles = lattice_triangles(M)
    edges = mixed_edges(triangles, cls)
    if not len(edges):
        return edges, np.zeros((0, 3))
    u, v = lattice[edges[:, 0]], lattice[edges[:, 1]]
    cu = cls[edges[:, 0]].astype(bool)
    lo, hi = np.zeros(len(edges)), np.ones(len(edges))           # lo side has class cu
    for _ in range(n_bisect):
        t = (lo + hi) / 2
        mid = _inside((1 - t)[:, None] * u + t[:, None] * v)
        same = classify(mid) == cu
        lo = np.where(same, t, lo)
        hi = np.where(same, hi, t)
    t = (lo + hi) / 2
    return edges, (1 - t)[:, None] * u + t[:, None] * v


def basin_polygons(lattice, cls, M, edges, points):
    """Polygons (in simplex x-y coordinates) covering the cooperative part of every lattice triangle."""
    xy = np.column_stack((lattice[:, 0] + 0.5 * lattice[:, 2], 0.5 * SQRT3 * lattice[:, 2]))
    cross = {(int(a), int(b)): np.array([p[0] + 0.5 * p[2], 0.5 * SQRT3 * p[2]]) for (a, b), p in zip(edges, points)}
    polys = []
    for tri in lattice_triangles(M):
        c = [bool(cls[k]) for k in tri]
        if not any(c):
            continue
        if all(c):
            polys.append(xy[list(tri)])
            continue
        poly = []
        for k in range(3):
            a, b = tri[k], tri[(k + 1) % 3]
            if c[k]:
                poly.append(xy[a])
            if c[k] != c[(k + 1) % 3]:
                poly.append(cross[(min(a, b), max(a, b))])
        polys.append(np.array(poly))
    return polys


def draw_basin(axis, lattice, cls, M, edges, points, color, zorder=0):
    """Fill the cooperative basin. Neighbouring pieces get a hairline edge in the fill colour so that
    no seams show between them."""
    from matplotlib.collections import PolyCollection
    polys = basin_polygons(lattice, cls, M, edges, points)
    if polys:
        axis.add_collection(PolyCollection(polys, facecolors=color, edgecolors=color, linewidths=0.3,
                                           antialiased=True, zorder=zorder))
