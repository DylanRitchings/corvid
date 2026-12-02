// Four solder holes for an optional I2C OLED (SSD1306, e.g. a 0.91" 128x32 module), at 2.54 mm pitch so the
// module's own pin header fits. Order is the usual module order: GND, VCC, SCL, SDA (check your module's
// silkscreen: some swap GND/VCC, so wire by the printed names). Through-hole, labelled on both sides, so it
// works on either half of the reversible board. Shares SDA/SCL with the trackpad (different I2C address).
const PINS = ['GND', 'VCC', 'SCL', 'SDA']
const params = {designator: 'DISP'}
PINS.forEach(n => params[n] = {type: 'net', value: undefined})

module.exports = {
  params,
  body: p => {
    const x = i => (-3.81 + 2.54 * i).toFixed(2)
    const pads = PINS.map((n, i) =>
      `(pad ${i + 1} thru_hole ${i == 0 ? 'rect' : 'circle'} (at ${x(i)} 0 ${p.r}) (size 1.7 1.7) (drill 1.0) (layers *.Cu *.Mask) ${p[n]})`)
    const labels = (layer, mirror) => PINS.map((n, i) =>
      `(fp_text user ${n} (at ${x(i)} -2.2 ${p.r}) (layer ${layer}) (effects (font (size 0.7 0.7) (thickness 0.1)) (justify ${mirror ? 'mirror' : 'left'})))`)
    return `
    (module OLED_Header_Reversible (layer F.Cu) (tedit 0)
      ${p.at}
      (fp_text reference "${p.ref}" (at 0 2.2) (layer F.SilkS) ${p.ref_hide} (effects (font (size 1 1) (thickness 0.15))))
      (fp_text value "" (at 0 0) (layer F.SilkS) hide (effects (font (size 1 1) (thickness 0.15))))
      ${labels('F.SilkS', false).join('\n      ')}
      ${labels('B.SilkS', true).join('\n      ')}
      ${pads.join('\n      ')}
    )`
  }
}
