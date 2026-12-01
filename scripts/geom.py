"""Shared geometry helpers: read ergogen outputs into shapely geometry."""
import math, os, yaml, ezdxf
from shapely.geometry import LineString, Polygon, box
from shapely.ops import polygonize, unary_union
from shapely import affinity

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'out')


def load_points():
    with open(f'{OUT}/points/points.yaml') as f:
        return yaml.safe_load(f)


def dxf_polygon(name, arc_seg_deg=3):
    doc = ezdxf.readfile(f'{OUT}/outlines/{name}.dxf')
    lines = []
    for e in doc.modelspace():
        t = e.dxftype()
        if t == 'LINE':
            lines.append(LineString([(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)]))
        elif t == 'ARC':
            c, r = e.dxf.center, e.dxf.radius
            a0, a1 = e.dxf.start_angle, e.dxf.end_angle
            if a1 < a0:
                a1 += 360
            n = max(2, int((a1 - a0) / arc_seg_deg) + 1)
            pts = [(c.x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                    c.y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
            lines.append(LineString(pts))
        elif t == 'CIRCLE':
            c, r = e.dxf.center, e.dxf.radius
            pts = [(c.x + r * math.cos(2 * math.pi * i / 72), c.y + r * math.sin(2 * math.pi * i / 72)) for i in range(73)]
            lines.append(LineString(pts))
        elif t == 'LWPOLYLINE':
            pts = [(p[0], p[1]) for p in e.get_points()]
            if e.closed:
                pts.append(pts[0])
            lines.append(LineString(pts))
    # snap each endpoint to the first endpoint seen within 0.01 mm so polygonize closes rings
    # (rounding can split two near-identical endpoints across a rounding boundary)
    seen = []
    def snap(p):
        for q in seen:
            if abs(p[0] - q[0]) < 0.01 and abs(p[1] - q[1]) < 0.01:
                return q
        seen.append(p)
        return p
    lines = [LineString([snap(l.coords[0])] + list(l.coords[1:-1]) + [snap(l.coords[-1])]) for l in lines]
    merged = unary_union(lines)
    polys = list(polygonize(merged))
    # Even-odd: biggest are outers; for our use, unify and handle holes by containment
    polys.sort(key=lambda p: -p.area)
    result = []
    for p in polys:
        placed = False
        for i, r in enumerate(result):
            if r.contains(p.representative_point()):
                result[i] = r.difference(p)
                placed = True
                break
        if not placed:
            result.append(p)
    return unary_union(result)


def key_rect(pt, w=19.05, h=19.05):
    r = box(-w / 2, -h / 2, w / 2, h / 2)
    r = affinity.rotate(r, pt['r'], origin=(0, 0))
    return affinity.translate(r, pt['x'], pt['y'])


def side_points(points, side):
    if side == 'l':
        return {k: v for k, v in points.items() if not k.startswith('mirror_')}
    return {k: v for k, v in points.items() if k.startswith('mirror_')}
