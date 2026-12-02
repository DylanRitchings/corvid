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


# B silk is read from the B side (left half), F silk from the F side (right half). RAW is pad 1 on the left, pad 13 on the right.
pad = {p.GetNumber(): p.GetPosition() for p in mcu.Pads() if p.GetNumber() in ('1', '13')}
for layer, side, jp, raw, inward, who in [(pcbnew.B_SilkS, 'LEFT', 'JP1', '1', 1, 'L'), (pcbnew.F_SilkS, 'RIGHT', 'JP2', '13', -1, 'R')]:
    c = mcu.GetPosition()
    text(f'Corvid 5x6+5  {side} HALF\nsolder all parts on THIS side\n+ bridge {jp} (not {"JP2" if jp == "JP1" else "JP1"})\nNANO: CHIPS FACE OUT',
         c.x, c.y - mm(1), layer, 0.8, 90)
    # "RAW" beside the RAW pad, inside the pin rows (the pad row is at the left edge of the nano for pad 1, right for 13)
    p = pad[raw]
    text('RAW' + TAG, p.x + inward * mm(2.6), p.y + mm(0.6), layer, 1.0, 90, True)
    j = fps[jp].GetPosition()
    text(f'BRIDGE ({who}){TAG}', j.x - mm(7), j.y, layer, 0.9, 0, True)

b.Save(PCB)
print('silk added')
