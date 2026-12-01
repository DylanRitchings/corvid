"""out/fit_a4.kicad_pcb: the routed board centred on an A4 landscape page, so kicad-cli can plot a 1:1 footprint-check
print (previews/pcb_fit_a4.pdf, made by build.sh). Run with KiCad's Python."""
import pcbnew

OUT = 'out/fit_a4.kicad_pcb'
b = pcbnew.LoadBoard('pcb/reversible.kicad_pcb')
c = b.GetBoardEdgesBoundingBox().Centre()
b.Move(pcbnew.VECTOR2I(pcbnew.FromMM(297 / 2) - c.x, pcbnew.FromMM(210 / 2) - c.y))
b.Save(OUT)
# PAGE_INFO isn't exposed to Python: set the paper in the saved file
s = open(OUT).read()
assert '(paper "A3")' in s
open(OUT, 'w').write(s.replace('(paper "A3")', '(paper "A4")', 1))
