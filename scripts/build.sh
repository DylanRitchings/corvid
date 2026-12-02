#!/usr/bin/env bash
# The whole pipeline, including every piece of reference material. Run it after ANY change to the sources
# (ergogen/, scripts/, pcb/ routing) so nothing goes stale:
#   scripts/build.sh            layout, case, DRC, gerbers, PCB renders, previews, A4 print
#   scripts/build.sh --reroute  same, but first rebuilds pcb/ from ergogen and autoroutes it
#                               (DESTROYS the current routing; needed whenever parts move)
# README.md and CLAUDE.md are hand-written: update them in the same change (see CLAUDE.md).
set -euo pipefail
cd "$(dirname "$0")/.."
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
quiet() { "$@" 2>&1 | grep -vE 'wxApp|image handler' || true; }  # KiCad's Python is noisy on stderr

echo '== layout'
npx --yes ergogen@4 ergogen -o out --debug > /dev/null
quiet "$KPY" scripts/export_fp.py
drc() { kicad-cli pcb drc --exit-code-violations --severity-error -o out/drc.rpt pcb/reversible.kicad_pcb > /dev/null; }
if [[ ${1:-} == --reroute ]]; then
  # Freerouting is nondeterministic and occasionally leaves a hair-thin clearance error: retry
  for attempt in 1 2 3; do
    echo "== PCB: prep + autoroute, attempt $attempt (this replaces the routing in pcb/)"
    quiet "$KPY" scripts/prep_pcb.py
    quiet "$KPY" scripts/route.py > /dev/null
    drc && break
    grep -E 'Found [1-9]|violation' out/drc.rpt || true
  done
fi
quiet "$KPY" scripts/silk.py
"$KPY" scripts/check_pcb_sync.py 2>&1 | grep -vE 'wxApp|image handler'; [[ ${PIPESTATUS[0]} == 0 ]]

echo '== PCB: DRC, gerbers, renders'
drc || { grep -E 'Found|violation' out/drc.rpt; echo 'DRC failed: see out/drc.rpt'; exit 1; }
G=$(mktemp -d)
kicad-cli pcb export gerbers -o "$G" -l F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts \
  pcb/reversible.kicad_pcb > /dev/null
kicad-cli pcb export drill -o "$G/" --generate-map --map-format gerberx2 --excellon-separate-th \
  pcb/reversible.kicad_pcb > /dev/null
rm -f gerbers/reversible_gerbers.zip && (cd "$G" && zip -q "$OLDPWD/gerbers/reversible_gerbers.zip" ./*)
rm -rf "$G"
for s in top bottom; do
  kicad-cli pcb render --side $s --quality high -w 1600 -h 1200 -o pcb/renders/reversible_$s.png \
    pcb/reversible.kicad_pcb > /dev/null
done
# 1:1 A4 print of the nano side seen from below, to check real parts against the footprints before ordering
quiet "$KPY" scripts/fit_print.py
kicad-cli pcb export pdf --mode-single --mirror --black-and-white --layers Edge.Cuts,B.Mask,B.Silkscreen \
  -o previews/pcb_fit_a4.pdf out/fit_a4.kicad_pcb > /dev/null

echo '== case + previews'
python3 scripts/case.py
python3 mount/mount.py > /dev/null
python3 scripts/preview.py
python3 scripts/print_a4.py > /dev/null
python3 scripts/render.py
python3 scripts/assembly.py
echo '== done: DRC clean, outputs and reference images regenerated'
