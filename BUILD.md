# Corvid build guide and checklist

Tick things off as you go. Part numbers and prices are in `SHOPPING.md`; the design is explained in `README.md`.
Nothing here has been built yet: the PCB is not fabricated and the trackpad is untested, so the "unknowns" at the
end are the things most likely to need a second try.

## 1. Before you order

- [ ] **Cart matches `SHOPPING.md`.** Remove anything that isn't a keyboard part. Check the diodes and hot-swap
      sockets are actually ticked for checkout, not left in a "not in checkout" bundle.
- [ ] **Quantities are per build, not per pack:** 70 sockets, 70 diodes, 2 breakout boards, 2 batteries,
      2 trackpads. Cables, switches and connectors come in packs, so one pack is plenty.
- [ ] **Print `previews/pcb_fit_a4.pdf` at 100 %** (no "fit to page"). The board is 162.8 mm wide: measure it.
      Lay the real parts on it and check each one fits its outline:
  - [ ] nice!nano sits on its footprint, USB toward the side marked USB
  - [ ] a hot-swap socket lines up with its pads
  - [ ] the battery plug fits the JST connector outline
  - [ ] the slide switch fits
  - [ ] the **reset switch (K012a003-1.6mm): all four legs land on the pads**. Generic 5.2 mm switches can be a
        little off, so check this before relying on it
- [ ] **Keycaps:** you need 70 at 1U. Count them.
- [ ] **Battery:** 503450, 3.7 V, with a **JST-PH 2.0** plug, 5 mm thick at most. Buy 2.
- [ ] **Trackpad:** the listing says TPS43-201A-S. Buy 2.
- [ ] **Trackpad connector cable and breakout:** 6-pin, **1.0 mm pitch** (this is a best guess, see the unknowns).
      Buy the cable and the breakout with the socket. Consider also buying the 0.5 mm versions as insurance.

## 2. When the parts arrive

Do these checks before soldering anything.

- [ ] **Battery plug:** with a multimeter, check the red wire is positive (about 3.7 to 4.2 V red to black). Look at
      which pin of the plug the red wire is on, and make sure it will line up with the **+** mark on the board.
      A reversed battery can destroy the nice!nano.
- [ ] **Trackpad connector:** hold the cable's contacts against the connector on the module (the small flip-lock
      connector). The spacing must match. If it does not, order the 0.5 mm cable and breakout.
- [ ] **Reset switch:** hold one against the board's reset pads again now that you have the real parts.
- [ ] **Keyboard board:** check the outline against your A4 print, and that "LEFT HALF" and "RIGHT HALF" are
      printed on opposite sides.

## 3. Soldering order (do each half separately)

The board is reversible. With "LEFT HALF" facing down it is the left half. Flip it so "RIGHT HALF" faces down for
the right half. **Every part goes on the side that faces down.** The key switches go in from the other side.
Ignore the empty copy of each footprint on the top side.

1. [ ] Hot-swap sockets and diodes (diode stripe toward the line on the silkscreen).
2. [ ] nice!nano sockets, then the nano. **Its chips must face AWAY from the board** (out of the bottom of the
       keyboard), on the side the silkscreen says "NANO: CHIPS FACE OUT". Chips-in swaps the pin rows and the power
       switch then puts battery voltage on the TX pin (P0.06, 3.6 V max): that can kill the nano. The "RAW" mark on
       the silkscreen is the pad that must meet the nano's RAW pin. Nanos pre-soldered with the chips facing the PCB
       (as on a normal Corne) must be desoldered and re-fitted: pins/sockets on the side opposite the chips.
3. [ ] **Power check with no battery:** with a multimeter, make sure there is no short between the positive
       pins (RAW, VCC, battery +) and ground.
4. [ ] Power from USB. Short each socket's two contacts with tweezers one at a time: every key should register.
5. [ ] Slide switch, reset switch, JST connector (the battery's + lead goes in the **middle** hole of the three).
6. [ ] Plug in the battery, with polarity already checked. Slide the switch on.
7. [ ] Key switches last.

## 4. Trackpad (optional, each half)

- [ ] **Solder bridge:** bridge only the pad pair on the side you are populating (the "left" one on the left half,
      the "right" one on the right). **Never bridge both**: that shorts power to ground.
- [ ] **Cable direction check (multimeter beep test):** plug the cable into the trackpad and the breakout. Touch
      one probe to the trackpad's pad labelled GND (along its bottom edge) and the other to each breakout hole. The
      hole that beeps is GND. Do the same for RDY. If RDY is hole 1 the cable is straight through, if it is hole 6
      the numbering is mirrored. The cable stays as it is: you only change which breakout hole each wire starts from.
- [ ] **Solder six short wires** from the breakout holes to the six labelled holes on the keyboard board, by name.
      The trackpad connector's order is: 1 RDY, 2 SDA, 3 GND, 4 VDD, 5 SCL, 6 NRST, and the board's holes are in the
      same order.
- [ ] **Do a continuity check** on each of the six wires before closing up.
- [ ] **Resistor pads (optional):** two pads marked "4k7" sit beside the SDA and SCL holes. Leave them empty. Fit
      a 4.7 kΩ 0805 resistor in each only if the trackpad is flaky.
- [ ] Stick the trackpad under the cover's top skin with no air gaps. Plain PLA or PETG only (no metallic or
      carbon filaments).

## 5. Firmware

- [ ] GitHub Actions builds both halves on every push: check with `gh run list`, then download the `firmware` artifact.
- [ ] Check the build log shows the trackpad driver enabled.
- [ ] Flash the left half and the right half (double-press reset to get the bootloader).
- [ ] The left half is the central. Pair it with your computer first, then check the right half connects.

## 6. Case

- [ ] **Print one top shell first** and check the key switches fit the holes before printing everything.
- [ ] Check the battery fits its bay (max 5 mm thick, 50 × 34 mm).
- [ ] M2 self-tapping screws: 14 for the case and 4 × 12 mm for the trackpad covers.
- [ ] Rubber feet in the four recesses on each half.

## 6b. OLED display (optional, later)

- [ ] The board has four holes (GND, VCC, SCL, SDA) at the non-USB end of the nano area. Leave them empty for now.
      Their joints sit just under the nano's board, so with the nano fitted add the display from the top face:
      solder four short wires into the holes from the top side (or fit a header before the nano and trim it flush).
- [ ] To add a display later you need a reprinted top shell with a window (not designed yet) and a firmware change.
      Wire by the names printed on the module, since some swap GND and VCC. Bridge the same solder jumper as for the trackpad.

## 7. Known unknowns (most likely to go wrong)

- The trackpad connector pitch is **unconfirmed**. 1.0 mm is a photo-based guess. If it is 0.5 mm you need the other
  cable and breakout, or you can solder wires straight to the six labelled pads on the module.
- The trackpad has not been tested on a nice!nano. Bench-test one on a spare nano if you can.
- The PCB has not been fabricated.
- Battery capacity on cheap cells is often lower than the label says. Fine for a wireless keyboard, but expect less.
