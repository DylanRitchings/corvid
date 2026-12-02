"""Build 3D-printable case (top shell with integrated plate + bottom plate) for both halves.

Stack (z, mm):  bottom plate 0-2 (nano/battery pockets down to 0.6) | standoffs 2-8 | PCB 8-9.6 | plate 13.1-14.6
The nice!nano hangs under the PCB, chips facing the PCB; the plate is closed over it.
"""
import sys, math, json
import os, numpy as np, trimesh
import manifold3d as m3
from shapely.geometry import Polygon, MultiPolygon, Point, box
from shapely.ops import unary_union, nearest_points
from shapely import affinity
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import *

BOTTOM_T = 2.0
STANDOFF_H = 6.0                # M2 female-female standoffs between bottom plate and PCB. The nano and the battery
PCB_BOT = BOTTOM_T + STANDOFF_H  # sit in pockets in the bottom plate (POCKET_FLOOR), so 6 mm is enough; build() checks it
POCKET_FLOOR = 0.6              # bottom plate left under the nano and battery pockets
BAT_T = 5.0                     # battery thickness (503450)
SOCKET_H = 1.85                 # Kailh MX hot-swap socket body under the PCB
PCB_T = 1.6
PCB_TOP = PCB_BOT + PCB_T
PLATE_TOP = PCB_TOP + 5.0       # MX spec: plate top 5mm above PCB top
PLATE_T = 1.5
RIB_DEPTH = 2.0                 # stiffening ribs below the 1.5mm plate, between switches
CLEAR = 0.5                     # PCB to wall gap
WALL = 2.6
SW_HOLE = 14.05
SW_POCKET = 15.6                # room for switch clips under the plate
MOUNT_BOSS_R = 2.6             # top-shell boss from the plate down onto the PCB at each mounting hole (H1..H6)
BOT_HEAD_H = 1.0                # bottom screw head recess (leaves 1 mm of plate; heads stand 0.4 proud, feet clear them)
FOOT_D, FOOT_RECESS = 10.0, 1.2  # rubber feet: GUESSED (user can't find theirs yet): diameter and how deep they sink in
SCREW_HOLE = 1.8                # M2 self-tapping into plastic (cover screws)
SCREW_CLEAR = 2.3               # M2 clearance (case screws pass through into the standoffs)
HEAD_D, HEAD_H = 4.2, 1.4
MAG_TIP_D = 8.4                 # user's magnetic USB-C tip (VAFOTON 9-pin): round face 8.4 mm, sticks out 6.7 mm from
MAG_TIP_L = 6.7                 # the nano (3.6 mm past the case wall); the 9.8 mm cable head snaps on outside the case
MAG_HEAD_D = 9.8
NANO_LIFT = 4.4                 # gap between the PCB and the nano's chip side on your sockets. User measured ~7.6 mm
                                # from the nano's back to the far side of the PCB (2026-12-02, rough): 7.6 - 1.6 - 1.6.
                                # The nano's back ends ~2 mm above the bottom plate (checked in build()).
RESET_HOLE = 3.5
BAT_L, BAT_W = 53.0, 36.0       # battery bay: 503450 (5 x 34 x 50 mm, ~1000 mAh) or anything smaller.
                                # Cells must be <= 5 mm thick: the hot-swap sockets hang down to ~z 8.
BAT_WALL_H = 3.0
POST_R = 1.8
# MagSafe mount: stick-on magnet ring inside on the bottom plate, puck snaps on from below through the plastic
MAG_RECESS_D = 57.0             # underside recess the MagSafe puck seats in (Apple puck is 55.9 mm)
MAG_RECESS_DEPTH = 1.0          # leaves BOTTOM_T - this (1 mm) of plastic between puck and magnet ring
MAG_RING_D = 57.0               # magnet ring outer diameter + clearance: inner edge of the locating lip
MAG_RING_ID = 44.0              # magnet ring inner diameter: PCB posts may stand inside it
MAG_LIP_W, MAG_LIP_H = 1.2, 0.8
# Azoteq TPS43 trackpad: taped to the underside of the skin of a separate raised cover (printed skin-down so
# the touch surface is smooth), screwed onto the plate over an opening the wires pass through. Azoteq tunes
# the module for 0.2-1.2 mm overlays. Use plain PLA/PETG: metallic / carbon-filled filaments can conduct and
# upset the sensor. Outline: ergogen trackpad_l/_r.
TP_RAISE = 9.0                  # touch surface height above the plate top (keycap tops are ~13.5)
TP_SKIN = 1.0                   # plastic over the pad
TP_CLEAR = 0.3                  # clearance around the 40.3 x 43.3 module
TP_WALL = 1.6                   # cover side walls
TP_EAR_R = 2.6                  # screw ears: full-height columns on the cover's top and bottom sides
TP_HEAD_D, TP_HEAD_H = 4.2, 1.4  # M2 x 12 pan/cheese head, recessed into the ear top
TP_BOSS_H = 2.5                 # boss under the plate for the screw to bite into (plate 1.5 + boss 2.5)

pts = load_points()


def cs(geom):
    geom = geom.buffer(0).simplify(0.02)
    polys = getattr(geom, 'geoms', [geom])
    contours = []
    for p in polys:
        ext = list(p.exterior.coords)[:-1]
        if Polygon(ext).exterior.is_ccw is False:
            ext = ext[::-1]
        contours.append(ext)
        for h in p.interiors:
            hc = list(h.coords)[:-1]
            if Polygon(hc).exterior.is_ccw:
                hc = hc[::-1]
            contours.append(hc)
    return m3.CrossSection(contours, m3.FillRule.EvenOdd)


def prism(geom, z0, z1):
    return m3.Manifold.extrude(cs(geom), z1 - z0).translate((0, 0, z0))


def fp_data(side):
    """Footprint bounding boxes + pad boxes, exported from the ergogen PCB by export_fp.py
    (so this script doesn't need KiCad's Python). The right half is the same reversible PCB
    flipped over, i.e. the left data mirrored across ergogen's mirror axis."""
    with open(os.path.join(OUT, 'footprints.json')) as f:
        d = json.load(f)
    if side == 'l':
        return d
    ax2 = pts['matrix_inner_fn']['x'] + pts['mirror_matrix_inner_fn']['x']  # 2 * axis x
    return {'footprints': {k: [ax2 - v[1], ax2 - v[0], v[2], v[3]] for k, v in d['footprints'].items()},
            'pads': [[ax2 - p[2], p[1], ax2 - p[0], p[3]] for p in d['pads']]}


def fp_boxes(side):
    return {k: tuple(v) for k, v in fp_data(side)['footprints'].items()}


def tp_geom(side):
    """Trackpad cover footprint: (inner opening = module + clearance, [ear centres]). One ear centred on
    the pad's top side and one on its bottom side, both 6 mm in from the inner-column end."""
    tp = dxf_polygon(f'trackpad_{side}')
    minx, miny, maxx, maxy = tp.bounds
    x = minx + 6 if side == 'l' else maxx - 6
    off = TP_CLEAR + TP_WALL + TP_EAR_R - 1.0  # ears overlap the wall by 1 mm
    return tp.buffer(TP_CLEAR, join_style=2), [Point(x, maxy + off), Point(x, miny - off)]


def usb_cut(side):
    """Round hole for the magnetic USB-C tip through the port housing, centred on the receptacle (on the nano's chip
    side, between it and the PCB). A plain USB-C plug's 8.3 mm shell passes it too, if its overmould is slim.
    Used on the top shell and the bottom plate (where it grooves the plate's edge)."""
    m = fp_boxes(side)['MCU1']
    cx, z = (m[0] + m[1]) / 2, PCB_BOT - NANO_LIFT + 1.6
    y0, y1 = m[3] - 12, m[3] + 15
    hole = m3.Manifold.cylinder(y1 - y0, MAG_TIP_D / 2 + 0.4, MAG_TIP_D / 2 + 0.4, 48).rotate((-90, 0, 0))
    return hole.translate((cx, y0, z))


def port_housing(side):
    """Rounded bump on the outside of the wall around the USB port, deep enough that the magnetic tip's face stands
    only 0.2 mm proud of it: the cable head snaps on against a flat face, so the port looks built in."""
    m = fp_boxes(side)['MCU1']
    cx, w = (m[0] + m[1]) / 2, MAG_HEAD_D + 4
    face = m[3] + MAG_TIP_L - 0.2
    r = 2.0
    return box(cx - w / 2 + r, m[3] - 5, cx + w / 2 - r, face - r).buffer(r, 24)


def build_cover(side):
    """Raised trackpad cover, in place (sits on the plate top). Pad tapes to the underside of the skin."""
    tp_in, ears = tp_geom(side)
    outer = unary_union([tp_in.buffer(TP_WALL, join_style=2)] + [e.buffer(TP_EAR_R, 48) for e in ears])
    z0, z1 = PLATE_TOP, PLATE_TOP + TP_RAISE
    cover = prism(outer, z0, z1) - prism(tp_in, z0 - 1, z1 - TP_SKIN)
    for e in ears:
        cover -= prism(e.buffer(SCREW_CLEAR / 2, 32), z0 - 1, z1 + 1)
        cover -= prism(e.buffer(TP_HEAD_D / 2, 32), z1 - TP_HEAD_H, z1 + 1)
    return cover


def boss_points(board, outer_line, n_target, avoid):
    """Pick screw boss locations spread around the outline (farthest-point sampling), outside `avoid`."""
    ring = outer_line.exterior
    L = ring.length
    cands = [p for p in (ring.interpolate(L * i / 400) for i in range(400)) if not avoid.contains(p)]
    # greedy farthest-point sampling starting from the lowest-left point
    chosen = [min(cands, key=lambda p: p.x + p.y)]
    while len(chosen) < n_target:
        nxt = max(cands, key=lambda p: min(p.distance(c) for c in chosen))
        chosen.append(nxt)
    return chosen


def build(side):
    board = dxf_polygon(f'board_{side}')
    sp = side_points(pts, side)
    fps = fp_boxes(side)
    cavity = board.buffer(CLEAR, join_style=1)
    shell = board.buffer(CLEAR + WALL, join_style=1)

    outer = unary_union([shell, port_housing(side)]).buffer(1.0, join_style=1).buffer(-1.0, join_style=1)
    mcu = fps['MCU1']; sw = fps['T1']; rst = fps['B1']
    # the case is held together through the PCB's mounting holes: screw up from the bottom plate into an M2
    # standoff, and down from the plate top through a boss and the PCB into the same standoff
    mounts = [Point((v[0] + v[1]) / 2, (v[2] + v[3]) / 2) for k, v in fps.items() if k.startswith('H')]

    # --- openings -----------------------------------------------------------------
    # The nice!nano hangs under the PCB, so the plate is closed over the MCU area (no ribs there).
    if PCB_BOT - NANO_LIFT - 1.6 < POCKET_FLOOR + 0.3:
        raise SystemExit(f'{side}: the nano hits its bottom-plate pocket: longer standoffs or lower nano sockets')
    if PCB_BOT - SOCKET_H - 0.3 < POCKET_FLOOR + BAT_T:
        raise SystemExit(f'{side}: a {BAT_T} mm battery in its pocket hits the hot-swap sockets: longer standoffs')
    elec = box(min(mcu[0], rst[0], fps['JST1'][0], sw[0]) - 1.5, min(rst[2], sw[2], fps['JST1'][2]) - 1.5,
               max(mcu[1], sw[1]) + 1.5, mcu[3] + 1.5)
    keyzone = unary_union([key_rect(p, SW_POCKET + 1.0, SW_POCKET + 1.0) for p in sp.values()])
    mcu_relief = elec.difference(keyzone).intersection(cavity)
    # power-switch slot in the inner wall, at the switch actuator height
    sw_cy = (sw[2] + sw[3]) / 2
    if side == 'l':
        sw_slot = box(sw[0] + 2, sw_cy - 5, sw[1] + 15, sw_cy + 5)
    else:
        sw_slot = box(sw[0] - 15, sw_cy - 5, sw[1] - 2, sw_cy + 5)

    sw_holes = unary_union([key_rect(p, SW_HOLE, SW_HOLE) for p in sp.values()])
    pockets = unary_union([key_rect(p, SW_POCKET, SW_POCKET) for p in sp.values()])

    # --- top shell ------------------------------------------------------------------
    top = prism(outer, BOTTOM_T, PLATE_TOP)
    top -= prism(cavity, BOTTOM_T - 0.01, PLATE_TOP - PLATE_T - RIB_DEPTH)          # main cavity
    top -= prism(pockets.intersection(cavity), BOTTOM_T, PLATE_TOP - PLATE_T)       # clip pockets
    top -= prism(mcu_relief, BOTTOM_T, PLATE_TOP - PLATE_T)                         # no ribs over MCU
    top -= prism(sw_holes, BOTTOM_T, PLATE_TOP + 1)                                  # switch holes
    top -= usb_cut(side)
    top -= prism(sw_slot, PCB_BOT - 4.0, PCB_BOT + 0.5)
    # trackpad: opening in the plate under the cover (wires to TP1), screw bosses under the plate for its ears
    tp_in, ears = tp_geom(side)
    top -= prism(tp_in, BOTTOM_T, PLATE_TOP + 1)
    for e in ears:
        top += prism(e.buffer(TP_EAR_R, 32).intersection(cavity), PLATE_TOP - PLATE_T - TP_BOSS_H, PLATE_TOP - 0.01)
        top -= prism(e.buffer(SCREW_HOLE / 2, 32), PLATE_TOP - PLATE_T - TP_BOSS_H - 0.01, PLATE_TOP + 1)
    for m in mounts:
        if pockets.distance(m) < SCREW_CLEAR / 2 + 0.6:
            raise SystemExit(f'{side}: mounting hole at {m.x:.1f},{m.y:.1f} is too close to a switch pocket')
        boss = m.buffer(MOUNT_BOSS_R, 32).difference(pockets.buffer(0.2)).intersection(cavity)
        top += prism(boss, PCB_TOP, PLATE_TOP - 0.01)
        top -= prism(m.buffer(SCREW_CLEAR / 2, 32), PCB_TOP - 1, PLATE_TOP + 1)
        top -= prism(m.buffer(HEAD_D / 2, 32), PLATE_TOP - HEAD_H, PLATE_TOP + 1)

    # --- bottom plate ---------------------------------------------------------------
    bot = prism(outer, 0, BOTTOM_T)
    for m in mounts:
        bot -= prism(m.buffer(SCREW_CLEAR / 2, 32), -1, BOTTOM_T + 1)
        bot -= prism(m.buffer(HEAD_D / 2, 32), -1, BOT_HEAD_H)
    # reset access hole (poke with a paperclip / SIM tool)
    rc = Point((rst[0] + rst[1]) / 2, (rst[2] + rst[3]) / 2)
    bot -= prism(rc.buffer(RESET_HOLE / 2, 32), -1, BOTTOM_T + 1)
    # pocket under the nano (lets the PCB sit lower)
    nano = box(mcu[0] - 1.0, mcu[2] - 1.0, mcu[1] + 1.0, mcu[3] + 1.0).intersection(cavity)
    bot -= prism(nano, POCKET_FLOOR, BOTTOM_T + 1)
    bot -= usb_cut(side)  # notch in the bottom plate's edge where the USB opening reaches below the top shell

    # battery cradle under the index/inner keys (sits below the hot-swap sockets)
    k1 = sp[('mirror_' if side == 'r' else '') + 'matrix_index_home']
    k2 = sp[('mirror_' if side == 'r' else '') + 'matrix_inner_bottom']
    bc = Point((k1['x'] + k2['x']) / 2, (k1['y'] + k2['y']) / 2)
    # slide it toward the outer columns until it (plus wall) fits inside the case: the inner end is
    # bounded by the notch under the trackpad area
    toward_outer = -1 if side == 'l' else 1
    for step in range(61):
        c = Point(bc.x + toward_outer * step * 0.5, bc.y)
        bat_in = box(c.x - BAT_L / 2, c.y - BAT_W / 2, c.x + BAT_L / 2, c.y + BAT_W / 2)
        if cavity.contains(bat_in.buffer(1.2 + 0.5, join_style=2)):
            break
    else:
        raise SystemExit(f'{side}: battery bay {BAT_L} x {BAT_W} does not fit')
    bc = c
    for m in mounts:
        if bat_in.buffer(1.2).distance(m) < 3:
            raise SystemExit(f'{side}: mounting hole at {m.x:.1f},{m.y:.1f} hits the battery bay')
    bat_wall = bat_in.buffer(1.2, join_style=2).difference(bat_in)
    # gap in the wall facing the connector for the leads
    gap_x = bat_in.bounds[2] if side == 'l' else bat_in.bounds[0] - 1.3
    bat_wall = bat_wall.difference(box(gap_x - 0.1, bc.y - 3, gap_x + 1.4, bc.y + 3))
    bot += prism(bat_wall, BOTTOM_T - 0.01, BOTTOM_T + BAT_WALL_H)
    bot -= prism(bat_in, POCKET_FLOOR, BOTTOM_T + 1)  # battery pocket

    # rubber-feet recesses, 4 near the extremes of the board, clear of the pockets (they'd meet from both sides)
    foot_r = FOOT_D / 2 + 0.3
    pocketed = unary_union([nano, bat_in]).buffer(foot_r + 1)
    feet = []
    inner = board.buffer(-9)
    minx, miny, maxx, maxy = inner.bounds
    for tgt in [(minx, maxy), (minx, miny), (maxx, maxy), (maxx, miny)]:
        cands = [inner.exterior.interpolate(inner.exterior.length * i / 300) for i in range(300)]
        cands = [q for q in cands if q.distance(rc) > 7 and all(q.distance(m) > foot_r + 3 for m in mounts)
                 and not pocketed.contains(q)]
        feet.append(min(cands, key=lambda q: (q.x - tgt[0]) ** 2 + (q.y - tgt[1]) ** 2))
    for f in feet:
        bot -= prism(f.buffer(foot_r, 48), -1, FOOT_RECESS)

    # MagSafe: puck recess underneath + lip locating the magnet ring on top, as close to the
    # board centroid as the battery bay, electronics, reset hole and feet allow (balance on the mount)
    mag_r = max(MAG_RECESS_D / 2, MAG_RING_D / 2 + MAG_LIP_W)
    keepout = unary_union([bat_in.buffer(1.2 + 1), elec.buffer(1), rc.buffer(RESET_HOLE / 2 + 1)]
                          + [f.buffer(foot_r + 1) for f in feet] + [m.buffer(HEAD_D / 2 + 1) for m in mounts])
    room = cavity.buffer(-(mag_r + 0.5)).difference(keepout.buffer(mag_r))
    if room.is_empty:
        raise SystemExit(f'{side}: no room for a {2 * mag_r:.0f} mm MagSafe recess')
    mc = nearest_points(room, board.centroid)[0]
    bot -= prism(mc.buffer(MAG_RECESS_D / 2, 128), -1, MAG_RECESS_DEPTH)
    bot += prism(mc.buffer(MAG_RING_D / 2 + MAG_LIP_W, 128).difference(mc.buffer(MAG_RING_D / 2, 128)),
                 BOTTOM_T - 0.01, BOTTOM_T + MAG_LIP_H)
    mag_ring = mc.buffer(mag_r + 1).difference(mc.buffer(MAG_RING_ID / 2 - 1))

    # PCB support posts in free spots under the PCB
    posts = []
    for p in sp.values():
        for dx in (-6.2, 6.2):
            c = affinity.rotate(Point(dx, -9.3), p['r'], origin=(0, 0))
            posts.append(Point(c.x + p['x'], c.y + p['y']))
    pad_shapes = [box(*p) for p in fp_data(side)['pads']]
    pads = unary_union(pad_shapes)
    avoid = unary_union([bat_in.buffer(3), elec.buffer(1), mag_ring] + [m.buffer(10) for m in mounts])
    good = []
    for c in posts:
        circ = c.buffer(POST_R)
        if (pads.distance(c) > 2.6 and board.buffer(-2).contains(circ) and not avoid.intersects(circ)
                and all(c.distance(g) > 25 for g in good)):
            good.append(c)
    for g in good:
        bot += prism(g.buffer(POST_R, 24), BOTTOM_T - 0.01, PCB_BOT)

    meta = dict(mounts=len(mounts), posts=len(good), feet=len(feet),
                magsafe_off_centre_mm=round(mc.distance(board.centroid), 1), magsafe_at=(round(mc.x, 1), round(mc.y, 1)),
                battery=tuple(round(v, 2) for v in bat_in.bounds))
    return top, bot, meta


def save(man, path, mirror_z=False):
    mesh = man.to_mesh()
    tm = trimesh.Trimesh(vertices=np.array(mesh.vert_properties)[:, :3], faces=np.array(mesh.tri_verts))
    # recentre at origin, z from 0
    tm.apply_translation(-np.array([tm.bounds[0][0], tm.bounds[0][1], 0]))
    if mirror_z:  # flip for printing (plate on the bed)
        tm.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0]))
        tm.apply_translation(-tm.bounds[0])
    tm.export(path)
    return tm


if __name__ == '__main__':
    CASE = os.path.join(ROOT, 'case')
    os.makedirs(CASE, exist_ok=True)
    for side, nm in [('l', 'left'), ('r', 'right')]:
        top, bot, meta = build(side)
        t = save(top, os.path.join(CASE, f'{nm}_top_case.stl'), mirror_z=True)
        b = save(bot, os.path.join(CASE, f'{nm}_bottom_plate.stl'))
        c = save(build_cover(side), os.path.join(CASE, f'{nm}_trackpad_cover.stl'), mirror_z=True)  # skin on bed
        assert c.is_watertight, f'{nm} trackpad cover not watertight'
        print(nm, meta, 'top watertight', t.is_watertight, 'bottom watertight', b.is_watertight,
              'top size', np.round(t.extents, 1))
