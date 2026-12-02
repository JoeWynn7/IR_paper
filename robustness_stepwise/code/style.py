"""Figure style for the stepwise-updating robustness figures.

Follows the 'Scheme A' conventions of verified/figure3_ed2-ed5_ed9/Extended_Data_Figure2_restyled.ipynb:
183 mm width, Arial -> Helvetica -> Liberation Sans, labels 7 pt, ticks 6 pt, panel letters 8 pt bold, axes 0.5 pt,
curves 1.1 pt, no grid, frameless legends. Regime colours of the paper are kept (without inertia grey, full one-step
blue, selected multi-step vermilion); stepwise updating gets a bluish green that stays distinguishable from both under
the common colour-vision deficiencies. Assessment and state colours follow Fig. 1 of the manuscript.
"""
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

MM = 1 / 25.4
FIG_WIDTH = 183 * MM
FS_LABEL, FS_TICK, FS_LETTER, FS_SMALL = 7, 6, 8, 6
INSTALLED = {f.name for f in font_manager.fontManager.ttflist}
SANS = next((n for n in ('Arial', 'Helvetica', 'Liberation Sans') if n in INSTALLED), 'DejaVu Sans')

INK, REF, SEPARATOR = '#222222', '#4D4D4D', '#D9D9D9'
C_NONE, C_ONE, C_RESET = '#8C8C8C', '#2D72B8', '#D1553A'
C_STEP = '#009E73'
C_STEP_DARK = '#00664A'
C_RESET_DARK = '#8C3520'
# Fig. 1 colours
C_NEG, C_POS = '#EE8FA4', '#7CC6E6'
C_G, C_B, C_W, C_S = '#5E86C8', '#E45A80', '#F2A65A', '#78B85E'
RULE_COLOR = {'reset': C_RESET, 'stepwise': C_STEP}
RULE_LABEL = {'reset': 'Direct reset', 'stepwise': 'Stepwise'}
NORM_NAMES = {'SC': 'Scoring', 'SH': 'Shunning', 'SJ': 'Stern Judging', 'SS': 'Simple Standing'}
LW_AXES, LW_CURVE, LW_REF = 0.5, 1.1, 0.5


def apply():
    plt.rcParams.update({
        'font.family': 'sans-serif', 'font.sans-serif': [SANS, 'DejaVu Sans'],
        'mathtext.fontset': 'custom', 'mathtext.rm': SANS, 'mathtext.it': f'{SANS}:italic',
        'mathtext.bf': f'{SANS}:bold', 'mathtext.sf': SANS, 'mathtext.cal': SANS, 'mathtext.fallback': 'stixsans',
        'font.size': FS_LABEL, 'axes.labelsize': FS_LABEL, 'axes.titlesize': FS_LABEL,
        'xtick.labelsize': FS_TICK, 'ytick.labelsize': FS_TICK, 'legend.fontsize': FS_LABEL - 0.5,
        'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK,
        'axes.edgecolor': INK, 'axes.linewidth': LW_AXES, 'axes.labelpad': 2.5,
        'xtick.major.width': LW_AXES, 'ytick.major.width': LW_AXES,
        'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'xtick.major.pad': 2, 'ytick.major.pad': 2,
        'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': False,
        'lines.linewidth': LW_CURVE, 'hatch.linewidth': 0.5, 'legend.frameon': False,
        'figure.dpi': 150, 'savefig.dpi': 600,
        'pdf.fonttype': 42, 'ps.fonttype': 42, 'svg.fonttype': 'none'})


def panel_letter(ax, letter, dx=19, dy=3):
    ax.annotate(letter, xy=(0, 1), xycoords='axes fraction', xytext=(-dx, dy), textcoords='offset points',
                fontsize=FS_LETTER, fontweight='bold', ha='left', va='baseline', color=INK)


def add_axes_in(fig, x, y, w, h):
    W, H = fig.get_size_inches()
    return fig.add_axes([x / W, y / H, w / W, h / H])


def save(fig, directory, stem, png=True):
    import os
    os.makedirs(directory, exist_ok=True)
    for ext in ('pdf', 'svg'):
        fig.savefig(os.path.join(directory, f'{stem}.{ext}'), bbox_inches='tight', pad_inches=.02, facecolor='white')
    if png:
        fig.savefig(os.path.join(directory, f'{stem}.png'), dpi=300, bbox_inches='tight', pad_inches=.02, facecolor='white')
