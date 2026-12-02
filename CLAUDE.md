# Corvid keyboard — project brief for Claude Code

Repo: github.com/DylanRitchings/corvid (public). Name "Corvid" (was "Corne+" / corne_plus).
Split ergonomic keyboard: Corne 6×3 alpha block + number row + F-row + a 5-key curved thumb fan per half
(35 keys/half, 70 total). Hot-swap MX, wireless nice!nano v2 socketed UNDER the PCB with its chips facing the PCB
(the user's nanos have pins out of the chip side; 2026-12-02 the footprint's pin rows were swapped for this
instead of desoldering), ZMK firmware,
3D-printed case (top shell with integrated plate + bottom plate). Everything is generated from source —
edit the sources and regenerate, never hand-edit generated files (except routing in KiCad, see below).

## Status / next steps
- [x] One reversible PCB (pcb/reversible.kicad_pcb) for both halves, routed, DRC 0 errors / 0 unconnected,
      gerbers in `gerbers/reversible_gerbers.zip`. Not yet fabricated or tested.
- [x] 2026-12-01: t5 curled in (hand test on the A4 print), TPS43 trackpad support on both halves (beside the
      home row), battery bay for ~1000 mAh, re-routed.
- [x] 2026-12-01: firmware builds on GitHub Actions (both halves, trackpad driver + split pointing compiled in).
- [ ] Trackpad: not hardware-tested; bench-test a TPS43 on a spare nice!nano before fabbing if possible.
      Wire it in the TP1 holes' order (from the datasheet). Unknown: whether AliExpress modules include an FFC cable.
- [ ] No copper pours near the nice!nano (MCU1); a pour kills Bluetooth range.
- [x] `NANO_LIFT` 4.4 = PCB to the nano's chip side (user: ~7.6 mm from the nano's back to the far side of the
      PCB, rough). Under the PCB its back is ~2 mm above the bottom plate. (On top it would stick ~1 mm above the
      plate and need a separate cover: tried, user preferred underneath.)
- [ ] Standoffs: user has 15 mm; recommended buying M2 × 6 (SHOPPING.md "Still to order"). STANDOFF_H 6 since
      2026-12-02 (user wanted it slimmer): nano + battery sit in bottom-plate pockets (POCKET_FLOOR 0.6).
- [ ] **REMIND THE USER: rubber feet size is a guess** (`FOOT_D, FOOT_RECESS` = 10 mm, 1.2 mm deep). They couldn't find
      their feet (2026-12-02) and will measure later; ask for the size before they print the bottom plates.
- [ ] Optional: JLCPCB/PCBWay assembly files (BOM + CPL) for the SMD parts.
- [ ] Test-print one top shell and check switch fit (SW_HOLE in case.py) before printing everything.

## Environment
- macOS. Software is installed declaratively via the user's nix config in `../nix` — add tools there
  (follow its existing structure; KiCad on macOS needs a nix-darwin `homebrew.casks` entry because nixpkgs
  KiCad is Linux-only). Show the diff and ask before rebuilding. Don't `brew install`/`pip install` globally.
- Needed: Node (for `npx ergogen@4`), Python 3 with numpy, shapely, manifold3d, trimesh, ezdxf, pyyaml,
  matplotlib (a project venv or nix shell is fine), KiCad 8+ (kicad-cli + its bundled Python for pcbnew),
  Java 17+ and Freerouting for routing.
- KiCad's Python on macOS: `/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3`.
  Only `export_fp.py` and `prep_pcb.py` need it; everything else runs with normal Python.

## Pipeline: `scripts/build.sh` (run after EVERY change)
`scripts/build.sh` runs everything and regenerates all reference material, so nothing goes stale:
```
npx ergogen@4 ergogen -o out --debug     # layout -> out/points, out/outlines (DXF), out/pcbs/reversible.kicad_pcb
<kicad-python> scripts/export_fp.py      # out/footprints.json (footprint + pad boxes; case.py mirrors it for the right)
[--reroute only] <kicad-python> scripts/prep_pcb.py   # pcb/reversible.kicad_pcb (rules, LEFT/RIGHT labels) + .dsn
[--reroute only] <kicad-python> scripts/route.py      # Freerouting (nix `freerouting`), 0.35 mm edge keepout
<kicad-python> scripts/silk.py           # builder silk on pcb/ (side text, RAW L/R marks, BRIDGE (L)/(R)); silk only
<kicad-python> scripts/check_pcb_sync.py # fails if pcb/ parts no longer match ergogen -> use --reroute
kicad-cli pcb drc (errors fail the build) / export gerbers + drill / render   # gerbers/*.zip, pcb/renders/*.png
<kicad-python> scripts/fit_print.py + kicad-cli pcb export pdf   # previews/pcb_fit_a4.pdf (1:1 parts-side print)
python3 scripts/case.py                  # case/*.stl (per half: top case, bottom plate, trackpad cover)
python3 mount/mount.py                   # mount/*.stl (armrest mount)
python3 scripts/preview.py               # previews/layout.png
python3 scripts/print_a4.py              # previews/layout_a4.pdf (1:1 hand-test printout, trackpad included)
python3 scripts/render.py                # previews/render_full.png (both halves + keycaps), case_*.png,
                                         # case_slices_left.png (openings vs parts)
python3 scripts/assembly.py              # previews/assembly.glb: block-model 3D assembly (both halves), one node
                                         # per part group. Published as a 3D viewer artifact (claude.ai/artifact/
                                         # Vi4v21j6kgqFAUPuKAVCmv; artifacts can't serve .glb, so it ships base64 in a .json)
```
`--reroute` overwrites `pcb/reversible.kicad_pcb` and destroys the routing; without it `pcb/` is the source of
truth for copper. Any move/add/remove of a PCB part or board-outline change needs `--reroute`
(check_pcb_sync.py enforces both). `--reroute` retries Freerouting up to 3 times until DRC is clean.
Reference material = README.md, CLAUDE.md, SHOPPING.md, previews/, pcb/renders/, gerbers/. build.sh regenerates
the images and fab files; README.md, CLAUDE.md and SHOPPING.md (BOM with £ estimates) are hand-written, so update
them in the same change (any part/hardware change touches the README BOM and SHOPPING.md). If you add a new
generated output or reference image, add its step to build.sh. `README 2.md` is an old stale duplicate.

## Layout (ergogen/config.yaml)
- Units: U = 19.05 mm. Columns (left half, outer→inner): outer, pinky, ring, middle, index, inner.
  Stagger vs previous column: 0, 0, +0.25U, +0.125U, −0.125U, −0.125U. Rows bottom→top: bottom, home, top, num, fn.
  F-row has an extra 0.25U gap (`fgap`).
- Thumb fan: zone `thumb`, 5 keys t1…t5 on an arc — `thumb_r: 130` mm radius, `thumb_step: −9.1°`, t1 splayed +4°,
  anchored to `matrix_middle_bottom` shifted [0.3U, −1.15U]. t4/t5 are the "extra" keys curving out toward the centre.
  t5 curls in a further `t5_curl` (−5°) about a tighter radius `t5_r` so it keeps the same spacing from t4
  (user asked for it after a hand test on the A4 print).
- Trackpad: `tp_w/tp_h/tp_x/tp_y` units; outlines `trackpad_l/_r` (the module, read by case.py) and `_tparea_*`
  (widens the board to the pad's right edge, `tpa_top`..`tpa_bot` = the pad's height + 0.5 mm). The pad is centred
  on the home row (`tp_y: -1U`, user's choice); above it only the nano's MCU area remains (user OK'd the step).
  TP1 + JP1/JP2 sit under the pad. The power slider position follows `tp_x`.
- Right half = ergogen mirror (`mirror_` prefixed points), used only for the right case outline. There is one
  PCB (`pcbs.reversible`, left geometry, `where: "-/^mirror_/"`); the right half is that PCB flipped over.
- Custom footprints in `ergogen/footprints/`: `mx_hotswap_rev` (sockets both sides; ergogen's `mx` reverse pad
  overlaps the mirrored hole), `nice_nano_rev` (one net param per pad), `jstph_rev` (3-hole, BAT+ middle),
  `tp_header_rev` (6 THT holes in TPS43 FPC order RDY, SDA, GND, VDD, SCL, RST).
- Board outline: union of key squares + MCU area rect + trackpad area, closed with expand +8 / −6 (round joints).
  geom.dxf_polygon snaps DXF endpoints within 0.01 mm (plain rounding once split a joint and returned an empty board).

## Electronics
- Matrix COL2ROW (diode cathode to row). Pro Micro pin numbers:
  cols outer→inner = 21, 20, 19, 18, 15, 14; rows fn=5, num=6, top=7, home=8, bottom=9, thumb=4.
  Thumbs t1..t5 use cols 18, 15, 14, 19, 20.
- Reversible: left half = parts on B, right half = board flipped, parts on F. Nano always socketed on the
  DOWN side, components facing the PCB (pins out of the chip side). `nice_nano_rev` puts the R row (RAW...) at
  local y −7.62 for that; ergogen's promicro (chips facing away) has it at +7.62. Mounting the nano the other way
  round swaps the rows and puts BAT on TX. On the right every pad meets the opposite row's pin
  (21↔2, 20↔3, 19↔4, 18↔5, 15↔6, 14↔7, 16↔8, 10↔9, RAW↔TX, GND↔RX, RST↔GND, VCC↔GND).
  GPIO pads carry left-build net names; the right ZMK overlay uses the partner pins.
- Power: JST1 (3-hole, either side) BAT_P/GND → T1 (slider, B) → RAW pad R1, or T2 (slider, F) → RAW_RIGHT pad L1.
  Each half populates only its own slider, so battery never reaches the TX pin. GND on R2 and L2 (RX grounded
  both halves; uart0 disabled in the dtsi). B1 (B) / B2 (F) reset bridge pads R3 (RST) ↔ L3 (RST_RIGHT).
  prep_pcb.py deletes T2's peg holes (they duplicate T1's).
- Trackpad (Azoteq TPS43, IQS572, I2C 0x74, either/both halves): TP1 holes; SDA/SCL/RDY/RST on the free pads
  P2/P3/P16/P10 (= pins 21/20/8/9 on the right). VDD = TP_VCC via jumper JP1 (B, from VCC pad R4) or JP2
  (F, from VCC_RIGHT pad L4). Bridging both shorts VCC to GND. Internal I2C pull-ups only (100 kHz); optional 0805 4.7 kΩ pull-up pads (R1: SDA→TP_VCC, R2: SCL→TP_VCC, footprint `pullup_rev`, pads on both sides) beside the TP1 holes, left empty unless the bus is flaky.
  ~2.7 mA touching / tens of µA idle; powered from switched VCC so ZMK cuts it on sleep. Battery bay was
  enlarged to ~1000 mAh (2026-12-01) to cover the trackpad's draw.
- Optional OLED: `oled_header_rev` (DISP1), 4 through-hole holes GND/VCC/SCL/SDA at 2.54 mm just past the nano's non-USB
  end (1.5 mm clear of its board). SDA/SCL = the trackpad's P2/P3 nets, VCC = TP_VCC (same solder jumper).
  Case (plate window) and ZMK display config are NOT done yet.
- Hot-swap Kailh MX sockets and diodes (SOD-123 / THT combo footprint) on both sides.
- pcbnew SWIG quirk: delete items with `Delete()`, not `Remove()`, or later objects come back as raw SwigPyObject.

## Case (scripts/case.py) — key parameters at the top of the file
- Z stack: bottom plate 0–2 (pockets to 0.6 under nano + battery), space under PCB 2–8 (standoffs), PCB 8–9.6,
  plate top 14.6 (MX: 5 mm above PCB). Plate 1.5 mm at switch clips + 2 mm ribs between switches.
- `STANDOFF_H` 6 (M2 F-F standoffs; `PCB_BOT` = BOTTOM_T + it; the minimum for BAT_T 5 in its pocket under SOCKET_H
  1.85, checked in build()), `POCKET_FLOOR` 0.6 (nano + battery pockets; feet keep clear of them),
  `FOOT_D/FOOT_RECESS` (guessed), `SW_HOLE` 14.05, `SW_POCKET` 15.6, `WALL` 2.6, `CLEAR` 0.5,
  `SCREW_HOLE` 1.8 (M2 self-tap; 3.2 for heat-set inserts), `NANO_LIFT` 4.4 (PCB to the nano's chip side).
  `usb_cut`: 9.2 mm round hole (no plug slot any more) for the user's magnetic USB-C tip (`MAG_TIP_D/L`, `MAG_HEAD_D`:
  8.4 mm tip, 6.7 mm out from the nano), through `port_housing` (rounded bump on the wall, MAG_HEAD_D + 4 wide, face
  0.2 mm behind the tip face so it looks built in; part of `outer`, so both the shell and the bottom plate get it),
  around the receptacle (chip side, z PCB_BOT − NANO_LIFT + 1.6); build fails if the nano's
  back would come within 0.5 mm of the bottom plate.
- Case fixing (user's choice: plain through-holes + bolts + their standoffs, no self-tap/inserts): PCB mounting
  holes `mount1..6` (`mounthole` footprint, 2.2 mm, 4.8 mm plated ring, no net) placed in config.yaml at key
  corners clear of clip pockets (>= 1.9 mm), pads (>= 3 mm), battery bay, electronics, covers and the MagSafe
  puck (that's why mount4 isn't top-right). case.py reads H* from footprints.json: top-shell boss (r 2.6, clipped
  by pockets) from PCB top to plate + M2 clearance hole + head counterbore in the plate; bottom plate through-hole
  + 1 mm head recess. Fails the build if a hole hits a pocket or the battery bay; feet/MagSafe/posts avoid them.
  No outside screw ears any more.
- Battery bay `BAT_L/BAT_W` 53 × 36 (503450, ~1000 mAh, max 5 mm thick: sockets hang to ~z 8). Starts centred
  between index_home and inner_bottom and slides toward the outer columns until it fits the cavity (the
  notch under the trackpad area blocks the inner end); fails the build if it can't fit.
- MagSafe mount (`MAG_*`): 57 mm × 1 mm puck recess on the bottom plate's underside + a lip inside locating a
  stick-on magnet ring over it (1 mm plastic between). Auto-placed nearest the board centroid clear of battery bay,
  electronics, reset hole, feet and mounting holes; PCB posts avoid the ring annulus but may stand inside its 44 mm hole.
- Top shell: plate closed over the nano, trackpad opening (cover on top), USB-C slot in the top wall below the PCB, power-switch slot in the inner wall,
  bosses + counterbored through-holes at the 6 PCB mounting holes. Exported flipped (plate on bed).
- Trackpad (`TP_*`, `tp_geom`, `build_cover`): separate raised cover `case/*_trackpad_cover.stl` (exported
  flipped, skin on the bed). Surface `TP_RAISE` 9 mm above the plate (caps ~13.5), skin `TP_SKIN` 1.0 (Azoteq:
  0.2–1.2 mm), walls 1.6, two full-height screw ears (top/bottom sides, 6 mm in from the inner-column end),
  M2 × 12 from the top into `TP_BOSS_H` bosses under the plate. Shell has an opening = module + 0.3 for the wires.
  Cover-to-keycap gap is ~2.1 mm (why `tp_x` uses 3.5 mm); keep it >= 1.5 if you move things.
- Bottom plate: reset poke hole, battery bay, PCB support posts (auto-placed away from
  pads and the mounts), 4 rubber-feet recesses, through-holes + head recesses for the standoff screws.
- Footprint positions come from out/footprints.json (right = mirrored) — if you move parts in config.yaml, re-run export_fp.py.
- Fits a Bambu A1 mini (180 mm bed) one part per plate: parts are ~169 × 152 mm. Keep them under 180.
- Geometry: shapely 2D → manifold3d extrude/boolean → trimesh STL. Verify outputs are watertight; render slices
  (see render.py / manifold `.slice(z)`) to check openings line up with footprints.

## Armrest mount (mount/: mount.py → mount/*.stl; mount/previews/ are old hand-made images, not regenerated)
Generic (any keyboard) Steelcase Leap V2 mount, independent of the Corne geometry. Nothing touches the pad: a two-half
clamp grips the POLE under the arm, a beam runs forward under the pad/bracket and rises in front of the pad end, and a deck
is bolted on top so the hand hangs over it at pad level (strap slots + 1/4"-20 nut trap for a tripod head; tilt comes
from the user's tripod). Optional right-arm mouse shelf laps under the deck's right edge. All joints are M5 (hardware
list in the script docstring). Pole is 21.4 x 42.7 mm (measured) and leans ~17 deg (top forward); the clamp is tilted to
match and a wedge gives the beam a vertical face. Pad 245 x 35 mm, pole top ~100 mm behind the pad front and ~60 mm
below the pad top come from photos (+-5 mm): re-measure before printing.
`PAD_W/PAD_T` are GUESSES (90 / 25 mm): measure and edit at the top of the script.

## Firmware (config/, build.yaml at the repo root)
- ZMK user-config layout at the repo root (ZMK's reusable workflow builds from there:
  `.github/workflows/build.yml` → zmkfirmware/zmk build-user-config.yml@main). Shield `corvid` left/right,
  board `nice_nano//zmk` (ZMK main, Zephyr 4.1). Every push touching config/ or build.yaml builds; the .uf2 files
  are in the run's `firmware` artifact. Check with `gh run list` / `gh run view`.
  Kconfig goes in `config/corvid.conf` (ZMK ignores a .conf in the shield dir unless it's named corvid_left/right):
  check the log's "Merged configuration" lines and the Kconfig dump for CONFIG_INPUT_TPS43=y.
  row-gpios/col-gpios live in the overlays: the right one uses the
  mirrored pins (rows 18,15,14,16,10,19; cols inner→outer 7,6,5,4,3,2) and col-offset 6.
  Matrix transform order: rows 0–4 left→right across both halves, then thumbs L t1..t5, R t5..t1.
- If the matrix/pins change in config.yaml, update corvid.dtsi + overlays to match.
- Trackpad: driver inomata137/zmk_driver_azoteq (west.yml; compatible `azoteq,tps43`, `CONFIG_INPUT_TPS43`,
  `enable-power-management`). `&tps43` node in the dtsi, pins per overlay (right overrides i2c0 pinctrl to
  P0.31/P0.29). Right pad -> `tps43_split` (zmk,input-split reg 0) -> listener on the left (central).
  No local west toolchain: GitHub Actions is the build check.
