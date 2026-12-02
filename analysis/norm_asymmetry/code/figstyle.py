"""Shared figure style for the norm-asymmetry analysis (static publication figures, 183 mm width)."""
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

MM = 1 / 25.4
WIDTH = 183 * MM

INK = '#191919'
INK2 = '#666666'
GRID = '#e7e7e7'
AXIS = '#c2c2c2'

# Semantic colours (validated with the dataviz palette validator, see README)
POS = '#257de0'          # positive assessments
NEG = '#e24d8b'          # negative assessments
TOL = '#f47230'          # tolerance / warning path (orange, as in manuscript Fig. 1)
STR = '#00b894'          # strictness / recovery path (teal; orange-teal passes CVD checks)
STRAT = {'DISC': '#257de0', 'ALLC': '#008a17', 'ALLD': '#e24d8b'}   # all-pairs validated
CAUSE = {                 # stacked-bar order bottom -> top; adjacent pairs validated
    'errors': '#a6a6a6',
    'refuse_good_disagree': '#257de0',
    'refuse_bad_condemned': '#f47230',
    'help_bad': '#6a4ce2',
    'refuse_bad_approved': '#00b894',
}
CAUSE_LABEL = {
    'errors': 'Implementation or assessment error',
    'refuse_good_disagree': 'DISC refuses a recipient the observer\nregards as good (disagreement)',
    'refuse_bad_condemned': 'Refusing a recipient regarded as bad\nis condemned (justified defection)',
    'help_bad': 'Helping a recipient regarded as bad\nis condemned',
    'refuse_bad_approved': 'ALLD refuses a recipient regarded as\nbad and is approved',
}
NORM_NAME = {'SC': 'Scoring', 'SH': 'Shunning', 'SJ': 'Stern Judging', 'SS': 'Simple Standing'}

# diverging map for the allocation share k1/K: teal (strictness-dominated) - grey - orange (tolerance)
ALLOC_CMAP = LinearSegmentedColormap.from_list(
    'alloc', ['#00664f', STR, '#bfe9df', '#efefef', '#fbd2bd', TOL, '#a33a0c'])


def setup():
    mpl.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': ['Liberation Sans', 'Arial', 'DejaVu Sans'],
        'font.size': 7, 'axes.titlesize': 7, 'axes.labelsize': 7,
        'xtick.labelsize': 6, 'ytick.labelsize': 6, 'legend.fontsize': 6,
        'axes.linewidth': 0.5, 'xtick.major.width': 0.5, 'ytick.major.width': 0.5,
        'xtick.major.size': 2.5, 'ytick.major.size': 2.5,
        'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
        'text.color': INK, 'axes.spines.top': False, 'axes.spines.right': False,
        'lines.linewidth': 1.0, 'lines.markersize': 3.5, 'legend.frameon': False,
        'pdf.fonttype': 42, 'svg.fonttype': 'none', 'savefig.dpi': 300,
        'mathtext.fontset': 'custom', 'mathtext.rm': 'Liberation Sans',
        'mathtext.it': 'Liberation Sans:italic', 'mathtext.bf': 'Liberation Sans:bold',
    })


def panel_label(ax, s, x=-0.18, y=1.06):
    ax.text(x, y, s, transform=ax.transAxes, fontsize=8, fontweight='bold', va='bottom', ha='left')


def save(fig, path_noext):
    for ext in ('pdf', 'svg', 'png'):
        fig.savefig(f'{path_noext}.{ext}', bbox_inches='tight', pad_inches=0.02)
