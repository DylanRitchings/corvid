import sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import *

pts = load_points()
fig, ax = plt.subplots(figsize=(16, 7))
for side in ['l', 'r']:
    b = dxf_polygon(f'board_{side}')
    for g in getattr(b, 'geoms', [b]):
        x, y = g.exterior.xy
        ax.fill(x, y, color='#2e7d32', alpha=0.25)
        ax.plot(x, y, color='#2e7d32')
    for name, p in side_points(pts, side).items():
        r = key_rect(p, 18, 18)
        x, y = r.exterior.xy
        ax.fill(x, y, color='#ddd', ec='k')
        ax.text(p['x'], p['y'], name.replace('mirror_', '').replace('matrix_', '').replace('thumb_', ''), ha='center', va='center', fontsize=5)
    m = dxf_polygon(f'_mcu_{side}')
    x, y = m.exterior.xy
    ax.plot(x, y, 'b--')
    tp = dxf_polygon(f'trackpad_{side}')
    ax.fill(*tp.exterior.xy, facecolor='#9ecae1', edgecolor='#1f5fa8', alpha=0.6)
    ax.text(tp.centroid.x, tp.centroid.y, 'trackpad', ha='center', va='center', fontsize=6)
ax.set_aspect('equal')
plt.savefig(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'previews', 'layout.png'), dpi=110, bbox_inches='tight')
