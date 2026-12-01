"""Export footprint + pad boxes from the ergogen PCB to JSON for case.py.
Run with KiCad's Python (needs pcbnew). Coordinates: mm, ergogen orientation (y up).
Only the left (as-drawn) geometry is exported; case.py mirrors it for the right half."""
import os, json, pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b = pcbnew.LoadBoard(os.path.join(ROOT, 'out', 'pcbs', 'reversible.kicad_pcb'))
mm = pcbnew.ToMM
fps, pads = {}, []
for f in b.GetFootprints():
    bb = f.GetBoundingBox(False)
    fps[f.GetReference()] = [mm(bb.GetLeft()), mm(bb.GetRight()), -mm(bb.GetBottom()), -mm(bb.GetTop())]
    for p in f.Pads():
        pb = p.GetBoundingBox()
        pads.append([mm(pb.GetLeft()), -mm(pb.GetBottom()), mm(pb.GetRight()), -mm(pb.GetTop())])
with open(os.path.join(ROOT, 'out', 'footprints.json'), 'w') as fh:
    json.dump({'footprints': fps, 'pads': pads}, fh, indent=1)
print(len(fps), 'footprints', len(pads), 'pads')
