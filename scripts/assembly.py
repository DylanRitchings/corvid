"""Simplified 3D model of the assembled keyboard, both halves (block models, not CAD-accurate) from the same footprint
data as the case: previews/assembly.glb (one node per part group, both halves in each). View it in any glTF viewer
(e.g. drag it onto https://gltf-viewer.donmccurdy.com) or the published 3D page. matplotlib can't depth-sort it, so
there's no PNG.

Parts are on the down side except switches/keycaps; the nano hangs under the PCB on machined-pin socket strips,
chips facing the PCB. The right half is the same board flipped, i.e. everything mirrored."""
import os, sys, math, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import case as C
from shapely.geometry import box, Point
from shapely import affinity

SPREAD = 60.0  # the layout puts the halves almost touching; spread the right one like on a desk (as render.py does)


def parts(SIDE, g):
    fps = C.fp_boxes(SIDE)
    sp = C.side_points(C.pts, SIDE)
    pb, pt = C.PCB_BOT, C.PCB_TOP
    sx = 1 if SIDE == 'l' else -1   # right half = mirror image
    dx = 0 if SIDE == 'l' else SPREAD

    def at(geom, p):
        """Key-local shapely geometry (as drawn for the left half) -> placed at ergogen point p."""
        geom = affinity.scale(geom, sx, 1, origin=(0, 0))
        return affinity.translate(affinity.rotate(geom, p['r'], origin=(0, 0)), p['x'], p['y'])

    def add(name, colour, man):
        g.setdefault(name, (colour, []))[1].append(man.translate((dx, 0, 0)))

    top, bot, meta = C.build(SIDE)
    add('case_top', (0.80, 0.80, 0.84, 0.35), top)
    add('case_bottom', (0.30, 0.30, 0.33, 1), bot)
    add('trackpad_cover', (0.80, 0.80, 0.84, 0.35), C.build_cover(SIDE))
    add('pcb', (0.10, 0.35, 0.20, 1), C.prism(C.dxf_polygon(f'board_{SIDE}'), pb, pt))

    for name, p in sp.items():
        # MX switch: lower housing in the plate, tapered upper housing, stem; keycap on top
        add('switches', (0.15, 0.15, 0.17, 1), C.prism(at(box(-7, -7, 7, 7), p), pt, C.PLATE_TOP))
        up = C.m3.Manifold.extrude(C.cs(box(-7.5, -7.5, 7.5, 7.5)), 5.5, 1, 0, (11 / 15, 11 / 15))
        add('switches', (0.15, 0.15, 0.17, 1), up.rotate((0, 0, p['r'])).translate((p['x'], p['y'], C.PLATE_TOP)))
        add('switches', (0.80, 0.15, 0.15, 1), C.prism(at(box(-2, -0.6, 2, 0.6), p), C.PLATE_TOP + 5.5, C.PLATE_TOP + 7))
        cap = C.m3.Manifold.extrude(C.cs(box(-9, -9, 9, 9)), 7.5, 1, 0, (12.5 / 18, 14 / 18))
        grp = 'keycaps_home' if 'home' in name else 'keycaps_thumb' if 'thumb' in name else 'keycaps'
        col = {'keycaps_home': (0.88, 0.48, 0.25, 1), 'keycaps_thumb': (0.48, 0.56, 0.65, 1)}.get(grp, (0.93, 0.92, 0.90, 1))
        add(grp, col, cap.rotate((0, 0, p['r'])).translate((p['x'], p['y'], C.PLATE_TOP + 6.0)))
        # Kailh hot-swap socket body under the PCB (left = B side copy of mx_hotswap_rev, KiCad y flipped)
        add('hotswap_sockets', (0.35, 0.35, 0.38, 1), C.prism(at(box(-5.6, 1.0, 4.6, 6.9), p), pb - 1.85, pb))
        add('hotswap_sockets', (0.75, 0.62, 0.35, 1), C.prism(at(box(-8.3, 1.3, -5.6, 3.8), p), pb - 0.3, pb))
        add('hotswap_sockets', (0.75, 0.62, 0.35, 1), C.prism(at(box(4.6, 4.3, 7.1, 6.3), p), pb - 0.3, pb))
        # SOD-123 diode 4.8 mm below the key centre
        add('diodes', (0.08, 0.08, 0.08, 1), C.prism(at(box(-1.4, -5.6, 1.4, -4.0), p), pb - 1.1, pb))

    # nice!nano on two 1x12 machined-pin strips, chips facing the PCB
    m = fps['MCU1']
    cx = (m[0] + m[1]) / 2
    y0 = m[3] - 3.81                   # first pin, 3.81 mm in from the USB end
    nano_top = pb - C.NANO_LIFT        # chip side
    for x in (cx - 7.62, cx + 7.62):
        add('nano_sockets', (0.12, 0.12, 0.12, 1), C.prism(box(x - 1.27, y0 - 27.94 - 1.27, x + 1.27, y0 + 1.27), nano_top, pb))
    add('nano', (0.10, 0.10, 0.12, 1), C.prism(box(cx - 8.89, m[2], cx + 8.89, m[3]), nano_top - 1.6, nano_top))
    add('nano_parts', (0.30, 0.30, 0.32, 1), C.prism(box(cx - 3.5, y0 - 15, cx + 3.5, y0 - 8), nano_top, nano_top + 0.9))
    add('nano_parts', (0.75, 0.75, 0.78, 1), C.prism(box(cx - 4.5, m[3] - 7.4, cx + 4.5, m[3] + 0.6), nano_top, nano_top + 3.2))

    # magnetic USB-C tip in the nano's port and the cable head snapped onto it (user's VAFOTON 9-pin cable)
    uz = nano_top + 1.6
    tip = C.m3.Manifold.cylinder(C.MAG_TIP_L, C.MAG_TIP_D / 2, C.MAG_TIP_D / 2, 40).rotate((-90, 0, 0))
    add('usb_cable', (0.20, 0.20, 0.22, 1), tip.translate((cx, m[3], uz)))
    head = C.m3.Manifold.cylinder(10, C.MAG_HEAD_D / 2, C.MAG_HEAD_D / 2, 40).rotate((-90, 0, 0))
    add('usb_cable', (0.12, 0.12, 0.13, 1), head.translate((cx, m[3] + C.MAG_TIP_L, uz)))

    # battery, JST, power switch, reset
    b = meta['battery']
    add('battery', (0.25, 0.40, 0.70, 1), C.prism(box(b[0] + 1.5, b[1] + 1, b[2] - 1.5, b[3] - 1), C.POCKET_FLOOR + 0.1, C.POCKET_FLOOR + 0.1 + C.BAT_T))
    j = fps['JST1']
    add('jst', (0.92, 0.92, 0.88, 1), C.prism(box(j[0] - 2.5, j[2] - 1.4, j[1] + 2.5, j[3] + 1.4), pb - 4.75, pb))
    t = fps['T1']; tc = ((t[0] + t[1]) / 2, (t[2] + t[3]) / 2)
    add('power_switch', (0.75, 0.75, 0.78, 1), C.prism(box(tc[0] - 1.3, tc[1] - 3.35, tc[0] + 1.3, tc[1] + 3.35), pb - 1.4, pb))
    ax = tc[0] + sx * 2.05  # actuator pokes toward the inner wall
    add('power_switch', (0.10, 0.10, 0.10, 1), C.prism(box(ax - 0.75, tc[1] - 0.75, ax + 0.75, tc[1] + 0.75), pb - 1.2, pb - 0.2))
    r = fps['B1']; rc = ((r[0] + r[1]) / 2, (r[2] + r[3]) / 2)
    add('reset', (0.75, 0.75, 0.78, 1), C.prism(box(rc[0] - 2.6, rc[1] - 2.6, rc[0] + 2.6, rc[1] + 2.6), pb - 1.6, pb))

    # trackpad module under the cover's skin
    tz = C.PLATE_TOP + C.TP_RAISE - C.TP_SKIN
    add('trackpad', (0.12, 0.30, 0.25, 1), C.prism(C.dxf_polygon(f'trackpad_{SIDE}'), tz - 1.2, tz))

    # standoffs + screws at the mounting holes
    for k, v in fps.items():
        if not k.startswith('H'):
            continue
        c = Point((v[0] + v[1]) / 2, (v[2] + v[3]) / 2)
        hexa = affinity.translate(Point(0, 0).buffer(2.3, 3), c.x, c.y)  # 6-sided ~4 mm across flats
        add('standoffs', (0.79, 0.64, 0.23, 1), C.prism(hexa, C.BOTTOM_T, pb))
        add('screws', (0.55, 0.56, 0.60, 1), C.prism(c.buffer(1.75, 24), C.PLATE_TOP - 1.4, C.PLATE_TOP - 0.1))
        add('screws', (0.55, 0.56, 0.60, 1), C.prism(c.buffer(1.75, 24), -0.4, C.BOT_HEAD_H))


def to_scene(g):
    scene = trimesh.Scene()
    for name, (col, mans) in g.items():
        meshes = []
        for man in mans:
            mm = man.to_mesh()
            meshes.append(trimesh.Trimesh(np.array(mm.vert_properties)[:, :3], np.array(mm.tri_verts), process=False))
        mesh = trimesh.util.concatenate(meshes)
        mat = trimesh.visual.material.PBRMaterial(baseColorFactor=[int(255 * c) for c in col],
                                                  metallicFactor=0.1, roughnessFactor=0.7,
                                                  alphaMode='BLEND' if col[3] < 1 else 'OPAQUE', doubleSided=True)
        mesh.visual = trimesh.visual.TextureVisuals(material=mat)
        scene.add_geometry(mesh, node_name=name, geom_name=name)
    return scene


if __name__ == '__main__':
    g = {}  # part group -> (colour rgba, [manifolds of both halves])
    for side in 'lr':
        parts(side, g)
    scene = to_scene(g)
    lo, hi = scene.bounds
    scene.apply_translation([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0])
    path = os.path.join(C.ROOT, 'previews', 'assembly.glb')
    scene.export(path)
    print('assembly: groups', len(g), 'glb', round(os.path.getsize(path) / 1e6, 1), 'MB')
