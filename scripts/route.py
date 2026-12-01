"""Autoroute pcb/reversible.kicad_pcb (fresh from prep_pcb.py) with Freerouting and save it routed.
Run with KiCad's Python. Freerouting ignores board-edge clearance, so the DSN is exported from a copy
whose outline is shrunk by EDGE_KEEPOUT; the session is then imported into the real board."""
import os, subprocess, pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(ROOT, 'pcb', 'reversible.kicad_pcb')
DSN, SES = PCB.replace('.kicad_pcb', '.dsn'), PCB.replace('.kicad_pcb', '.ses')
EDGE_KEEPOUT = 0.35  # mm, on top of Freerouting's 0.2 mm clearance -> clears KiCad's 0.5 mm edge rule

b = pcbnew.LoadBoard(PCB)
assert not b.GetTracks(), 'board already routed: re-run prep_pcb.py first'
outline = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(outline, False)
outline.Deflate(pcbnew.FromMM(EDGE_KEEPOUT), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, pcbnew.FromMM(0.01))
for d in [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]:
    b.Delete(d)  # not Remove(): that leaves dangling SWIG objects that break the next LoadBoard
edge = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_POLY)
edge.SetPolyShape(outline); edge.SetLayer(pcbnew.Edge_Cuts); edge.SetFilled(False)
b.Add(edge)
assert pcbnew.ExportSpecctraDSN(b, DSN), 'DSN export failed'

# -mp 15: with the trackpad added, -mp 40 sat at "2 unrouted" for 400+ passes; 15 converged in ~1 min.
# Freerouting is nondeterministic: build.sh --reroute retries up to 3 times until DRC is clean.
subprocess.run(['freerouting', '--gui.enabled=false', '-de', DSN, '-do', SES, '-mp', '15'], check=True, timeout=1800)

r = pcbnew.LoadBoard(PCB)
assert pcbnew.ImportSpecctraSES(r, SES), 'SES import failed'
r.Save(PCB)
print('tracks', len(r.GetTracks()))
