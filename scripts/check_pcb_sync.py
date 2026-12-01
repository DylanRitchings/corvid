"""Fail if the routed board in pcb/ no longer matches the ergogen layout in out/ (parts added, removed
or moved), i.e. the layout changed and the board needs `scripts/build.sh --reroute`. Run with KiCad's Python."""
import os, sys, pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def parts(path):
    return {f.GetReference(): (pcbnew.ToMM(f.GetPosition().x), pcbnew.ToMM(f.GetPosition().y), f.GetOrientationDegrees())
            for f in pcbnew.LoadBoard(path).GetFootprints()}


def same(a, b):
    # KiCad rounds ergogen's footprint angles to whole degrees when it saves the board, so allow 0.5 deg
    return a and b and abs(a[0] - b[0]) < 0.01 and abs(a[1] - b[1]) < 0.01 and abs((a[2] - b[2] + 180) % 360 - 180) < 0.5


def outline_area(path):
    poly = pcbnew.SHAPE_POLY_SET()
    pcbnew.LoadBoard(path).GetBoardPolygonOutlines(poly, False)
    return pcbnew.ToMM(pcbnew.ToMM(poly.Area()))


src, dst = (os.path.join(ROOT, d, 'reversible.kicad_pcb') for d in (os.path.join('out', 'pcbs'), 'pcb'))
want, have = parts(src), parts(dst)
diff = sorted(r for r in want.keys() | have.keys() if not same(want.get(r), have.get(r)))
if abs(outline_area(src) - outline_area(dst)) > 1:
    diff.insert(0, 'board outline')
if diff:
    sys.exit(f'pcb/reversible.kicad_pcb is stale vs ergogen ({len(diff)} differences, e.g. {diff[:5]}): '
             'run scripts/build.sh --reroute')
print('pcb/ matches the ergogen layout')
