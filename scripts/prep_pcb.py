"""Convert the ergogen board to KiCad format with fab-friendly rules and side labels, plus a DSN for autorouting.

One reversible PCB: parts on B = left half, board flipped with parts on F = right half."""
import os, pcbnew
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(ROOT, 'pcb')
NAME = 'reversible'

os.makedirs(PCB, exist_ok=True)
b = pcbnew.LoadBoard(os.path.join(ROOT, 'out', 'pcbs', f'{NAME}.kicad_pcb'))
ds = b.GetDesignSettings()
ds.m_TrackMinWidth = pcbnew.FromMM(0.2)
ds.m_MinClearance = pcbnew.FromMM(0.2)
ds.m_ViasMinSize = pcbnew.FromMM(0.6)
ds.m_MinThroughDrill = pcbnew.FromMM(0.3)
nc = ds.m_NetSettings.GetDefaultNetclass()
nc.SetTrackWidth(pcbnew.FromMM(0.25)); nc.SetClearance(pcbnew.FromMM(0.2))
nc.SetViaDiameter(pcbnew.FromMM(0.6)); nc.SetViaDrill(pcbnew.FromMM(0.3))

fps = {f.GetReference(): f for f in b.GetFootprints()}
pos = fps['MCU1'].GetPosition()
# The F and B power switches share the same two peg holes: drop T2's copies so the drill file has no duplicates.
for p in [p for p in fps['T2'].Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH]:
    fps['T2'].Delete(p)
# board text, RAW marks and jumper labels: scripts/silk.py (build.sh runs it after this)

dst = os.path.join(PCB, f'{NAME}.kicad_pcb')
b.Save(dst)
b = pcbnew.LoadBoard(dst)
pcbnew.ExportSpecctraDSN(b, os.path.join(PCB, f'{NAME}.dsn'))
nets = {n for n in b.GetNetsByName().keys() if n}
print(NAME, 'footprints', len(b.GetFootprints()), 'nets', len(nets))
