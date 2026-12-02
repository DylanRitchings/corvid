"""Add the builder-facing silkscreen to pcb/reversible.kicad_pcb (board text, RAW marks, jumper labels).

Idempotent and silk-only, so it never touches copper: build.sh runs it every time, after any --reroute.
Run with KiCad's Python."""
import os, pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(ROOT, 'pcb', 'reversible.kicad_pcb')
TAG = '​'  # zero-width mark so reruns find (and replace) only our own text

b = pcbnew.LoadBoard(PCB)
fps = {f.GetReference(): f for f in b.GetFootprints()}
for d in [d for d in b.GetDrawings() if d.GetClass() == 'PCB_TEXT' and (d.GetText().startswith('Corvid') or TAG in d.GetText())]:
    b.Delete(d)  # Delete, not Remove (pcbnew SWIG quirk, see CLAUDE.md)
mcu = fps['MCU1']
mm = pcbnew.FromMM


def text(s, x, y, layer, size, angle=0, bold=False):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    t.SetPosition(pcbnew.VECTOR2I(int(x), int(y)))
    t.SetLayer(layer)
    t.SetMirrored(layer == pcbnew.B_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(0.2 if bold else 0.15))
    t.SetTextAngleDegrees(angle)
    b.Add(t)


# B silk is read from the B side (the left half's down side), F silk from the F side (the right half's down side).
# The nano goes on the UP side, chips facing the PCB, so each face carries both halves' RAW marks:
# RAW is pad 1 on the left half and pad 13 on the right, whichever face you look at.
pad = {p.GetNumber(): p.GetPosition() for p in mcu.Pads() if p.GetNumber() in ('1', '13')}
c = mcu.GetPosition()
for layer, side, jp in [(pcbnew.B_SilkS, 'LEFT', 'JP1'), (pcbnew.F_SilkS, 'RIGHT', 'JP2')]:
    text(f'Corvid {side} HALF: this side down\nparts on this side, bridge {jp}\nNANO on TOP, chips facing PCB\nnano RAW pin on RAW {side[0]} pad',
         c.x, c.y - mm(1), layer, 0.8, 90)
    for num, inward, who in [('1', 1, 'L'), ('13', -1, 'R')]:  # pad 1 row at -x, pad 13 row at +x
        p = pad[num]
        text(f'RAW {who}{TAG}', p.x + inward * mm(2.6), p.y + mm(1.6), layer, 1.0, 90, True)
    j = fps[jp].GetPosition()
    text(f'BRIDGE ({side[0]}){TAG}', j.x - mm(7), j.y, layer, 0.9, 0, True)

b.Save(PCB)
print('silk added')
