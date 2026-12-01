"""1:1 printable layout, one half per A4 page -> previews/layout_a4.pdf.
Print at 100% / "actual size"; check the 100 mm scale bar with a ruler."""
import sys, os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import *

MM = 1 / 25.4
W, H = 297, 210  # A4 landscape, mm
pts = load_points()
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'previews', 'layout_a4.pdf')


def label(name):
    """'matrix_inner_home' -> 'inner\\nhome', 'thumb_t3_cluster' -> 't3'."""
    n = name.replace('mirror_', '')
    if n.startswith('thumb_'):
        return n.split('_')[1]
    return '\n'.join(n.replace('matrix_', '').split('_'))


with PdfPages(out) as pdf:
    for side in ['l', 'r']:
        fig = plt.figure(figsize=(W * MM, H * MM))
        ax = fig.add_axes([0, 0, 1, 1])
        b = dxf_polygon(f'board_{side}')
        minx, miny, maxx, maxy = b.bounds
        cx, cy = (minx + maxx) / 2, (miny + maxy) / 2 - 6  # leave room for the title + scale bar
        ax.set_xlim(cx - W / 2, cx + W / 2)
        ax.set_ylim(cy - H / 2, cy + H / 2)
        ax.axis('off')
        ax.plot(*b.exterior.xy, color='0.55', lw=0.8)
        tp = dxf_polygon(f'trackpad_{side}')
        ax.fill(*tp.exterior.xy, facecolor='#dbe9f6', edgecolor='#1f5fa8', lw=1.2, hatch='///')
        tc = tp.centroid
        ax.text(tc.x, tc.y, 'TPS43\ntrackpad\n40 x 43 mm', ha='center', va='center', fontsize=9,
                color='#1f5fa8', weight='bold', bbox=dict(fc='white', ec='none', pad=1.5))
        for name, p in side_points(pts, side).items():
            home = 'home' in name
            ax.fill(*key_rect(p, 18, 18).exterior.xy, facecolor='#ffe9a8' if home else 'white',
                    edgecolor='black', lw=1.0)
            ax.plot(p['x'], p['y'], '+', color='0.35', ms=6, mew=0.6)
            ax.text(p['x'], p['y'] - 5, label(name), ha='center', va='center', fontsize=7,
                    rotation=p['r'], linespacing=1.0)
        name = 'LEFT' if side == 'l' else 'RIGHT'
        ax.text(cx - W / 2 + 12, cy + H / 2 - 10, f'Corvid {name} half, 1:1', fontsize=14, weight='bold')
        ax.text(cx - W / 2 + 12, cy + H / 2 - 16,
                'Squares = 18 mm keycaps, + = switch centre, yellow = home row, blue = trackpad',
                fontsize=8, color='0.3')
        x0, y0 = cx - W / 2 + 15, cy - H / 2 + 10
        ax.plot([x0, x0 + 100], [y0, y0], 'k', lw=1.2)
        for t in range(0, 101, 10):
            ax.plot([x0 + t, x0 + t], [y0 - (2 if t % 50 else 3), y0], 'k', lw=0.8 if t % 50 else 1.2)
        ax.text(x0 + 50, y0 + 3, '100 mm: print at 100% / actual size, then check with a ruler',
                ha='center', fontsize=8)
        pdf.savefig(fig)
        plt.close(fig)
print(out)
