"""Generic Steelcase Leap V2 mount for any keyboard: clamps to the (leaning) POLE under the arm, nothing touches the pad.
M5 hardware.

Per arm print: clamp_left + clamp_right, beam, deck. Right arm also: mouse_shelf.  (mount/*.stl)
  clamp_left/right  two-half clamp around the pole, tilted to match its lean (bolts run across the front and rear walls,
                    2 mm gap closes as you tighten). A wedge on the front gives the beam a vertical mounting face.
  beam              bolts to that face, runs forward UNDER the pad/bracket, rises in front of the pad end
  deck              lap-bolted onto the riser top, overhanging past the pad end so the hand hangs over it. Strap slots for
                    velcro-ing any keyboard / a tripod, 1/4"-20 bolt hole with nut trap
  mouse_shelf       bolts under the deck's right edge, plate at the deck's underside level

Hardware per arm: 4x M5x40 + 4 nuts (clamp), 2x M5x20 (beam to clamp), 4x M5x16 (deck to beam); shelf: 4x M5x12.
Bolts into plastic are self-tapped into 4.2 mm pilot holes (set TAP_D = 6.4 for M5 heat-set inserts).

Frame: x=0 pole/pad centre, y=0 pad front end (pad runs to -y), z=0 pad top. Chair numbers come from the user's photos
(ruler in shot), so they are +-5 mm: re-measure POLE_TOP_Y/Z and TILT_DEG before printing.
"""
import os, sys, math
import numpy as np
import manifold3d as m3
from shapely.geometry import Point, Polygon, box
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
from case import prism, save

# --- chair ---------------------------------------------------------------------------------------
PAD_W, PAD_T, PAD_L = 90.0, 35.0, 245.0   # pad width is only used for the collision check
STEM_W, STEM_D = 21.4, 42.7     # pole cross-section: across (x) by fore-aft, measured perpendicular to the pole
STEM_R = 5.0                    # pole corner radius
POLE_TOP_Y, POLE_TOP_Z = -100.0, -60.0   # centre of the pole's top end (under the bracket); pad top is z=0
TILT_DEG = 17.0                 # pole leans: top forward, bottom back
CLAMP_GAP = 30.0                # clamp top sits this far down the pole (clears the release button under the bracket)
SHIM = 0.0                      # extra cavity room each side, e.g. 1.0 if you line the clamp with 1 mm rubber
# --- hardware ------------------------------------------------------------------------------------
M5_CLEAR, TAP_D = 5.5, 4.2
HEAD_D, HEAD_DEPTH = 10.0, 5.2
NUT_AF, NUT_T = 8.0, 4.0
# --- clamp (local frame: z along the pole, 0 = clamp top, y fore-aft) ---------------------------------
WALL_S, WALL_F, GAP = 8.0, 12.0, 2.0   # side walls, front/rear walls, split gap
CLAMP_H = 50.0
CLAMP_BOLT_Z = (-10.0, -40.0)
WEDGE_Z = (-45.0, -5.0)         # local z range of the beam-mount wedge
WEDGE_IN = 2.0                  # how far the wedge overlaps into the front wall (keeps clear of the bolt holes)
# --- beam ----------------------------------------------------------------------------------------
BEAM_W, ARM_H, FLANGE_T, FLANGE_W = 16.0, 34.0, 8.0, 48.0
RISER_Y = (2.0, 40.0)
# --- deck ----------------------------------------------------------------------------------------
DECK_W, DECK_D, DECK_T, DECK_Y0 = 170.0, 165.0, 5.0, 1.0
TAB_L = RISER_Y[1] - DECK_Y0
RIB_H, RIB_T = 12.0, 3.0
TRIPOD_NUT_AF, TRIPOD_NUT_T = 11.1, 5.6   # 1/4"-20 hex nut
STRAP_W = 25.0
DECK_BOLTS = [(x, y) for x in (-16, 16) for y in (10, 32)]   # world frame
# --- mouse shelf (deck frame, y measured from the deck's rear edge) --------------------------------
SHELF_X0, SHELF_Y0, SHELF_Y1, SHELF_W, SHELF_T, TAB_T = 30.0, 45.0, 160.0, 120.0, 5.0, 8.0
SHELF_RIB_H, SHELF_RIBS_Y = 10.0, (55, 85, 115, 145)
SHELF_BOLTS = [(40, 75), (40, 130), (75, 75), (75, 130)]   # two lines 35 mm apart resist the prying moment

T = math.radians(TILT_DEG)
CLAMP_TOP = (POLE_TOP_Y - CLAMP_GAP * math.sin(T), POLE_TOP_Z - CLAMP_GAP * math.cos(T))   # axis point (y, z) at clamp top


def pt(yl, zl):
    """Clamp-local (y, z) -> world (y, z)."""
    return (CLAMP_TOP[0] + yl * math.cos(T) + zl * math.sin(T), CLAMP_TOP[1] - yl * math.sin(T) + zl * math.cos(T))


def to_world(man):
    return man.rotate((-TILT_DEG, 0, 0)).translate((0, CLAMP_TOP[0], CLAMP_TOP[1]))


def cyl(x, y, d, z0, z1):
    return prism(Point(x, y).buffer(d / 2, 32), z0, z1)


def bx(x0, y0, x1, y1, z0, z1):
    return prism(box(x0, y0, x1, y1), z0, z1)


def along_y(poly, y0, y1):
    """Extrude an (x, z) polygon along y from y0 to y1."""
    return m3.Manifold.extrude(m3.CrossSection([poly], m3.FillRule.EvenOdd), y1 - y0).rotate((90, 0, 0)).translate((0, y1, 0))


def along_x(poly_yz, x0, x1):
    """Extrude a (y, z) polygon along x from x0 to x1."""
    pts = [(-z, y) for y, z in poly_yz]
    return m3.Manifold.extrude(m3.CrossSection([pts], m3.FillRule.EvenOdd), x1 - x0).rotate((0, 90, 0)).translate((x0, 0, 0))


def hole_x(y, z, d, x0, length):
    return prism(Point(0, 0).buffer(d / 2, 32), 0, length).rotate((0, 90, 0)).translate((x0, y, z))


def hole_y(x, z, d, y0, length):
    return prism(Point(0, 0).buffer(d / 2, 32), 0, length).rotate((-90, 0, 0)).translate((x, y0, z))


def hex_x(y, z, x0, length):
    r = (NUT_AF + 0.3) / math.sqrt(3)
    hexa = Polygon([(r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i))) for i in range(6)])
    return prism(hexa, 0, length).rotate((0, 90, 0)).translate((x0, y, z))


def rounded(g, r):
    return g.buffer(-r).buffer(r)


def wedge_geom():
    """World y/z numbers for the beam mount: face plane Yf and the z range."""
    oy = STEM_D / 2 + WALL_F
    za, zb = pt(oy - WEDGE_IN, WEDGE_Z[1])[1], pt(oy - WEDGE_IN, WEDGE_Z[0])[1]
    zl = (za - CLAMP_TOP[1] + oy * math.sin(T)) / math.cos(T)    # local z where the outer face is at world height za
    yf = pt(oy, zl)[0] + 0.05                                    # the face reaches furthest forward there
    return yf, za, zb


def clamp_halves():
    sx, sy = STEM_W / 2, STEM_D / 2
    ox, oy = sx + WALL_S, sy + WALL_F
    c = prism(rounded(box(-ox, -oy, ox, oy), 4), -CLAMP_H, 0)
    c -= prism(rounded(box(-sx - 0.2 - SHIM, -sy - 0.2 - SHIM, sx + 0.2 + SHIM, sy + 0.2 + SHIM), STEM_R), -CLAMP_H - 1, 1)
    c = to_world(c)
    # wedge: gives the beam a VERTICAL mounting face on the tilted clamp front
    yf, za, zb = wedge_geom()
    a, b = pt(oy - WEDGE_IN, WEDGE_Z[1]), pt(oy - WEDGE_IN, WEDGE_Z[0])
    c += along_x([a, b, (yf, b[1]), (yf, a[1])], -ox, ox)
    c -= bx(-GAP / 2, -400, GAP / 2, 400, -400, 400)
    wall_y = (-(sy + WALL_F / 2), sy + WALL_F / 2)
    bolts = [pt(y, z) for y in wall_y for z in CLAMP_BOLT_Z]
    for y, z in bolts:
        c -= hole_x(y, z, M5_CLEAR, -ox - 1, 2 * ox + 2)
    zm = (za + zb) / 2
    for x in (-14, 14):        # beam flange bolts, self-tapped into the wedge/front wall
        c -= hole_y(x, zm, TAP_D, yf - 11, 11.1)
    big = 800
    left = c ^ bx(-big, -big, 0, big, -big, big)
    right = c ^ bx(0, -big, big, big, -big, big)
    for y, z in bolts:
        left -= hole_x(y, z, HEAD_D, -ox - 1, HEAD_DEPTH + 1)
        right -= hex_x(y, z, ox - 4.5, 5.5)
    return left, right


def beam():
    yf, za, zb = wedge_geom()
    zm = (za + zb) / 2
    b = bx(-FLANGE_W / 2, yf, FLANGE_W / 2, yf + FLANGE_T, zb, za)
    b += bx(-BEAM_W / 2, yf + FLANGE_T - 0.01, BEAM_W / 2, RISER_Y[0] + 14, zb, zb + ARM_H)
    b += bx(-BEAM_W / 2, RISER_Y[0], BEAM_W / 2, RISER_Y[1], zb, -20.99)
    # T-top with 45 deg underside (prints without supports)
    b += along_y([(-25, 0), (25, 0), (25, -4), (8, -21), (-8, -21), (-25, -4)], RISER_Y[0], RISER_Y[1])
    for x in (-14, 14):
        b -= hole_y(x, zm, M5_CLEAR, yf - 1, FLANGE_T + 2)
    for x, y in DECK_BOLTS:
        b -= cyl(x, y, TAP_D, -11, 1)
    return b


def deck():
    """Deck frame: x centred, y=0 at the deck's rear edge, top face z=DECK_T, underside z=0 (lap on the riser top)."""
    d = bx(-DECK_W / 2, 0, DECK_W / 2, DECK_D, 0, DECK_T)
    for x in (-25, 25):                                           # ribs under the overhang (clear of strap lanes)
        d += bx(x - RIB_T / 2, TAB_L + 2, x + RIB_T / 2, DECK_D - 2, -RIB_H, 0.01)
    d += bx(-DECK_W / 2 + 2, DECK_D - 4, DECK_W / 2 - 2, DECK_D - 1, -8, 0.01)   # front stiffening rim
    cy = (TAB_L + DECK_D) / 2                                     # tripod bolt hole + nut trap
    d += cyl(0, cy, 22, -8, 0.01)
    r = TRIPOD_NUT_AF / math.sqrt(3) + 0.3
    hexa = Polygon([(r * math.cos(math.radians(60 * i)), cy + r * math.sin(math.radians(60 * i))) for i in range(6)])
    d -= prism(hexa, -9, -8 + TRIPOD_NUT_T + 0.4)
    d -= cyl(0, cy, 6.8, -9, DECK_T + 1)
    for x in (-50, 0, 50):                                        # strap slots (strap runs along y)
        for y in (TAB_L + 14, DECK_D - 12):
            d -= bx(x - (STRAP_W + 1) / 2, y - 1.75, x + (STRAP_W + 1) / 2, y + 1.75, -1, DECK_T + 1)
    for x, y in [(x, y - DECK_Y0) for x, y in DECK_BOLTS] + SHELF_BOLTS:   # M5 clearance + counterbore
        d -= cyl(x, y, M5_CLEAR, -1, DECK_T + 1)
        d -= cyl(x, y, HEAD_D, DECK_T - 3, DECK_T + 1)
    return d


def shelf():
    """Deck frame. Top face z=0 (flush with the deck underside), tab laps under the deck's right edge."""
    s = bx(SHELF_X0, SHELF_Y0, DECK_W / 2 + SHELF_W, SHELF_Y1, -SHELF_T, 0)
    s += bx(SHELF_X0, SHELF_Y0, DECK_W / 2, SHELF_Y1, -TAB_T, 0)
    xe = DECK_W / 2 + SHELF_W
    for y in SHELF_RIBS_Y:     # ribs under the plate, perpendicular to the deck edge
        s += bx(DECK_W / 2 - 5, y - RIB_T / 2, xe - 2, y + RIB_T / 2, -SHELF_T - SHELF_RIB_H, -SHELF_T + 0.01)
    s += bx(xe - 2 - RIB_T, SHELF_Y0 + 2, xe - 2, SHELF_Y1 - 2, -SHELF_T - SHELF_RIB_H, -SHELF_T + 0.01)   # outer edge rib
    for x, y in SHELF_BOLTS:
        s -= cyl(x, y, TAP_D, -TAB_T + 1, 1)
    return s


def pieces():
    left, right = clamp_halves()
    return dict(clamp_left=left, clamp_right=right, beam=beam(),
                deck=deck().translate((0, DECK_Y0, 0)), mouse_shelf=shelf().translate((0, DECK_Y0, 0)))


def on_bed(man, rot=(0, 0, 0)):
    man = man.rotate(rot)
    b = man.bounding_box()
    return man.translate((0, 0, -b[2]))


def environment():
    pole = prism(rounded(box(-STEM_W / 2, -STEM_D / 2, STEM_W / 2, STEM_D / 2), STEM_R), -250, 0)
    pole = pole.rotate((-TILT_DEG, 0, 0)).translate((0, POLE_TOP_Y, POLE_TOP_Z))
    return dict(pad=bx(-PAD_W / 2, -PAD_L, PAD_W / 2, 0, -PAD_T, 0),
                bracket=bx(-30, -PAD_L + 20, 30, -6, POLE_TOP_Z, -PAD_T), pole=pole)


if __name__ == '__main__':
    a = pieces()
    env = environment()
    allp = {**a, **env}      # self-check: assembled parts must not overlap each other, the pad, the bracket or the pole
    names = list(allp)
    for i, n in enumerate(names):
        for n2 in names[i + 1:]:
            if n in env and n2 in env:
                continue
            assert (allp[n] ^ allp[n2]).volume() < 1e-3, f'{n} overlaps {n2}'
    parts = {'clamp_left': on_bed(a['clamp_left'], (0, 90, 0)), 'clamp_right': on_bed(a['clamp_right'], (0, -90, 0)),
             'beam': on_bed(a['beam']), 'deck': deck(), 'mouse_shelf': shelf()}
    for name, man in parts.items():
        flip = name in ('deck', 'mouse_shelf')
        t = save(man, os.path.join(HERE, f'{name}.stl'), mirror_z=flip)
        assert t.is_watertight and max(t.extents) < 180, (name, t.is_watertight, t.extents)
        print(f'{name:12s} size={np.round(t.extents, 1).tolist()}')
