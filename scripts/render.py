"""Shaded matplotlib renders of the case parts."""
import sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import case


def tm(man):
    mesh = man.to_mesh()
    return np.array(mesh.vert_properties)[:, :3], np.array(mesh.tri_verts)


def draw(ax, man, color, light=np.array([0.4, -0.5, 1.0]), alpha=1.0):
    v, f = tm(man)
    tris = v[f]
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    l = light / np.linalg.norm(light)
    shade = 0.35 + 0.65 * np.clip(n @ l, 0, 1)
    c = np.array(matplotlib.colors.to_rgb(color))
    cols = np.clip(shade[:, None] * c[None, :], 0, 1)
    pc = Poly3DCollection(tris, facecolors=cols, edgecolors='none', alpha=alpha)
    ax.add_collection3d(pc)
    return v


def view(parts, path, elev=55, azim=-80, zscale=1.0, title=None):
    fig = plt.figure(figsize=(12, 8))
    ax = fig.add_subplot(111, projection='3d')
    allv = []
    for man, col in parts:
        allv.append(draw(ax, man, col))
    v = np.vstack(allv)
    mn, mx = v.min(0), v.max(0)
    ax.set_xlim(mn[0], mx[0]); ax.set_ylim(mn[1], mx[1]); ax.set_zlim(mn[2], mx[2])
    ax.set_box_aspect((mx[0] - mn[0], mx[1] - mn[1], (mx[2] - mn[2]) * zscale))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    if title:
        ax.set_title(title)
    plt.savefig(path, dpi=110, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def slices(man, path, zs):
    """Top-down cross-sections at the given heights, with the footprints/trackpad overlaid, to check that
    openings line up."""
    fig, axs = plt.subplots(1, len(zs), figsize=(5 * len(zs), 5))
    tp = case.dxf_polygon('trackpad_l')
    for ax, (z, what) in zip(axs, zs):
        rings = [np.array(p) for p in man.slice(z).to_polygons() if len(p) > 2]
        signed = lambda r: 0.5 * np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1])
        for r in sorted(rings, key=lambda r: -signed(r)):  # outlines (CCW, positive) first, then holes on top
            ax.fill(*r.T, color='#bbb' if signed(r) > 0 else 'white', ec='k', lw=0.4)
        for k, b in case.fp_boxes('l').items():
            if not k.startswith(('S', 'D')):
                ax.plot([b[0], b[1], b[1], b[0], b[0]], [b[2], b[2], b[3], b[3], b[2]], 'r', lw=0.6)
        ax.plot(*tp.exterior.xy, 'b--', lw=0.8)
        ax.set_title(f'z = {z:.1f} mm: {what}', fontsize=9)
        ax.set_aspect('equal'); ax.set_axis_off()
    fig.suptitle('Left top shell slices (red = PCB parts, blue = trackpad)')
    plt.savefig(path, dpi=110, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def keycaps(side, z0=case.PLATE_TOP + 6.0, h=7.5):
    """Simple sculpt-less keycaps (18 mm base tapering to 12.5 x 14 mm top) at every switch, as
    (manifold, colour) pairs: home row and thumbs get accent colours."""
    out = []
    for name, p in case.side_points(case.pts, side).items():
        cap = case.m3.Manifold.extrude(case.cs(case.box(-9, -9, 9, 9)), h, 1, 0, (12.5 / 18, 14 / 18))
        cap = cap.rotate((0, 0, p['r'])).translate((p['x'], p['y'], z0))
        out.append((cap, '#e07a3f' if 'home' in name else '#7a8fa6' if 'thumb' in name else '#ecebe6'))
    return out


def full_render(path):
    """Both halves assembled: bottom plate, top shell, keycaps, trackpad surface outlined."""
    parts = []
    for side in 'lr':
        top, bot, _ = case.build(side)
        parts += [(bot, '#2b2b2e'), (top, '#3c3d42'), (case.build_cover(side), '#55575e'),
                  (case.build_cover(side, 'nano'), '#55575e')]
        parts += keycaps(side)
    # one collection so matplotlib depth-sorts faces across parts (per-part collections draw in list order)
    vs, fs, cs, n = [], [], [], 0
    split_x = (case.pts['matrix_inner_fn']['x'] + case.pts['mirror_matrix_inner_fn']['x']) / 2
    for man, col in parts:
        v, f = tm(man)
        if v[:, 0].mean() > split_x:
            v = v + [60, 0, 0]  # the layout puts the halves almost touching; spread them like on a desk
        vs.append(v); fs.append(f + n); cs += [col] * len(f); n += len(v)
    v, f = np.vstack(vs), np.vstack(fs)
    tris = v[f]
    nrm = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    light = np.array([0.3, -0.6, 1.0]); light /= np.linalg.norm(light)
    shade = 0.45 + 0.55 * np.clip(nrm @ light, 0, 1)
    rgb = np.clip(shade[:, None] * np.array([matplotlib.colors.to_rgb(c) for c in cs]), 0, 1)
    fig = plt.figure(figsize=(16, 9))
    ax = fig.add_subplot(111, projection='3d')
    ax.add_collection3d(Poly3DCollection(tris, facecolors=rgb, edgecolors='none'))
    mn, mx = v.min(0), v.max(0)
    ax.set_xlim(mn[0], mx[0]); ax.set_ylim(mn[1], mx[1]); ax.set_zlim(mn[2], mx[2])
    ax.set_box_aspect((mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]))
    ax.view_init(elev=42, azim=-75)
    ax.set_axis_off()
    ax.set_title(f'Corvid assembled: case, keycaps, trackpad cover ({case.TP_RAISE:g} mm above the plate)')
    plt.savefig(path, dpi=140, bbox_inches='tight', facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    full_render(os.path.join(case.ROOT, 'previews', 'render_full.png'))
    top, bot, _ = case.build('l')
    slices(top, os.path.join(case.ROOT, 'previews', 'case_slices_left.png'),
           [(case.PCB_BOT - 1, 'power switch slot'), (case.PLATE_TOP - 2.5, 'USB slot, clip pockets, cover screw bosses'),
            (case.PLATE_TOP - 0.5, 'plate: switch holes, trackpad + nano openings')])
    view([(bot, '#555555'), (top, '#d8d8e0'), (case.build_cover('l'), '#9aa7c7'), (case.build_cover('l', 'nano'), '#9aa7c7')],
         os.path.join(case.ROOT, 'previews', 'case_left_assembled.png'), title='Left half – top shell on bottom plate, trackpad + nano covers')
    view([(top, '#d8d8e0')], os.path.join(case.ROOT, 'previews', 'case_top_underside.png'), elev=-60, azim=-80, title='Top shell from below (clip pockets / ribs)')
    view([(bot, '#555555')], os.path.join(case.ROOT, 'previews', 'case_bottom_plate.png'), elev=50, azim=-80, title='Bottom plate (PCB support posts)')
