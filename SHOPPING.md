# Corvid shopping list

Everything for **both halves**, except filament and the parts already on hand (see the end).
Prices are rough GBP estimates incl. shipping (late 2026, not live-checked): UK shops / AliExpress.
Notes for each numbered item are under its table.

## Still to order (as of 2026-12-02)

Everything in the tables further down is ordered or already on hand except these:

| What | Qty | Spec | Est. £ |
| --- | --- | --- | --- |
| PCB (#1 below) | 5 | `gerbers/reversible_gerbers.zip`, 2-layer, 1.6 mm, JLCPCB / PCBWay | 25–45 |
| M2 standoffs | 12 (6 per half) | **M2 × 6 mm, female-female**, brass hex (a pack of 20–50) | 3–5 |
| M2 screws, top | 12 | **M2 × 8**, button head (ISO 7380: 3.5 mm wide, 1.3 mm tall) | 2–4 |
| M2 screws, bottom | 12 | **M2 × 4** (or × 5), button head as above | 2–4 |
|  |  | **Subtotal** (PCB is also counted in the core build below) | 32–58 |

- The PCB doesn't depend on any measurement still pending (standoff length, nano height): those only change the
  printed case, so you can order it now.
- Standoffs: **6 mm, not your 15 mm ones.** The nano and battery sit in pockets in the bottom plate, so 6 mm is the
  lowest that fits the 5 mm battery. 15 mm would make the case 9 mm taller. Longer ones work if you set `STANDOFF_H`
  in `scripts/case.py`, at the cost of height.
- Rubber feet: you have some but can't find them. The case assumes 10 mm round ones sunk 1.2 mm into the bottom
  plate; once you find them, measure and update `FOOT_D, FOOT_RECESS` in `scripts/case.py`.
- Screws: machine screws (not self-tapping). The top head sinks into a 4.2 × 1.4 mm counterbore in the plate, so
  the head must be at most 4 mm wide and 1.4 mm tall. Pan head DIN 7985 (4 × 1.6 mm) also works but stands 0.2 mm
  proud. Shops sell packs of 50–100, so buy one of each length.

## Core build

| #   | Qty | Part                                    | Est. £ |
| --- | --- | --------------------------------------- | ------ |
| 1   | 5   | PCB (`gerbers/reversible_gerbers.zip`)  | 25–45  |
| 2   | 2   | nice!nano low-profile socket kit        | 12–18  |
| 3   | 70  | Kailh MX hot-swap sockets               | 8–12   |
| 4   | 70  | 1N4148W diodes, SOD-123                 | 2–4    |
| 5   | 2   | MSK-12C02 SMD slide switch              | 2–3    |
| 6   | 2   | JST-PH 2.0 side-entry, S2B-PH-K         | 2–4    |
| 7   | 2   | 6 × 6 mm low-profile SMD tactile switch | 2–4    |
| 8   | 2   | LiPo 503450, ~1000 mAh, JST-PH 2.0 plug | 14–22  |
| 9   | 1   | M2 self-tapping screw assortment        | 5–8    |
| 10  | 8   | 10 mm round rubber bumpons              | 3–5    |
|     |     | **Subtotal**                            | 75–125 |

1. 2-layer, 1.6 mm, any colour, JLCPCB / PCBWay. One design for both halves (5 = 2 + 3 spares).
   Over 100 × 100 mm, so not the cheapest tier.
2. Mill-Max 315-43-112-41-003000 strips (4 × 12-pin per kit) + matching pins.
3. Qty is what the build needs; shops sell 3–7 in packs (usually 10+), so buy a pack if you have none, and
   skip any you already have. 5 = power, 6 = battery, 7 = reset (Alps SKQG footprint).

<!-- separate list, so Markdown keeps the numbers 8 and 9 instead of renumbering them 4 and 5 -->
8. Max 50 × 34 × **5 mm thick**; smaller fits. **Check plug polarity** vs the + on the silkscreen.
9. Self-tapping, trackpad covers only: 4 × M2 × 12 pan/cheese head.
   The case itself bolts together on standoffs and machine screws: see "Still to order" at the top.

## Trackpads (both halves; halve for one)

| #   | Qty | Part                               | Est. £ |
| --- | --- | ---------------------------------- | ------ |
| 11  | 2   | Azoteq TPS43-201A-S                | 20–40  |
| 12  | 2   | 6P FFC cable, 1.0 mm pitch, 10 cm  | 2–4    |
| 13  | 2   | 6P FPC breakout, 1.0 mm socket     | 2–4    |
| 14  | 1   | Silicone wire, 28–30 AWG           | 4–6    |
| 15  | 1   | Thin double-sided tape (3M 9080)   | 3–5    |
| 16  | 4   | 4.7 kΩ 0805 SMD resistors (optional) | 0–1    |
|     |     | **Subtotal**                       | 30–60  |

11. AliExpress; "201A" = standard module with adhesive. End-of-life: buy now.
12. Cables come in packs of 10. **J1 pitch is unconfirmed** (Azoteq datasheet v1.02 doesn't state it; photo
    estimate says 1.0 mm). J1 pin order is confirmed (Table 2.1): 1 RDY, 2 SDA, 3 GND, 4 VDDHI, 5 SCL, 6 NRST,
    same as TP1. If unsure, also buy a 0.5 mm cable and the "With 0.5MM Socket" breakout and keep whichever fits.
13. "FPC 1.0-2.54MM, With 1.0MM Socket, 6P". Its 2.54 mm holes are in two zigzag rows (1 and 2 side by side):
    wire by the printed numbers.
14. 6 wires per pad, to the TP1 holes.
15. Only if the pads arrive without adhesive.
16. Only if I2C is unreliable on the internal pull-ups. The board has two empty "4k7" pads per half (SDA and SCL
    to VDD), 2 resistors per half, so 4 for both.

## Optional

| #   | Qty | Part                                     | Est. £ |
| --- | --- | ---------------------------------------- | ------ |
| 17  | 2   | Stick-on MagSafe magnet ring, ≤ 57 mm OD | 5–10   |
| 18  | 1   | M5 bolt/nut assortment (armrest mount)   | 8–12   |
| 19  | 1   | Velcro straps (mount deck)               | 4–6    |
| 20  | 1–2 | 0.91" 128×32 SSD1306 I2C OLED (display)  | 2–4    |
|     |     | **Subtotal**                             | 0–35   |

18. Per arm: 4 × M5 × 40 + 4 nuts, 2 × M5 × 20, 4 × M5 × 16; mouse shelf + 4 × M5 × 12.
20. Not needed for the first build: the board has four holes for it (GND, VCC, SCL, SDA) but the case and firmware are
    not set up yet (see README, "OLED display"). Four-pin I2C module, about 30 × 11.5 mm.

## Total

| Item            | Est. £  |
| --------------- | ------- |
| Core build      | 75–125  |
| Two trackpads   | 30–60   |
| **Total**       | 105–185 |
| Optional extras | 0–30    |

## Already have (not in the totals)

| Qty | Part            | Check                                                 |
| --- | --------------- | ----------------------------------------------------- |
| 2   | nice!nano v2    | v2 or same-pinout clone; needs the socket kit (#2)    |
| 70  | MX switches     | 3-pin or 5-pin both fit; spares help                  |
| 70  | Keycaps, all 1U | Count them: full-size ~85 1U, TKL ~70–75, 60 % ~45–50 |
