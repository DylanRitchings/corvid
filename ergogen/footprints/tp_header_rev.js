// Six solder holes for the Azoteq TPS43 trackpad, in the order of its FPC connector J1
// (1 RDY, 2 SDA, 3 GND, 4 VDD, 5 SCL, 6 NRST). Through-hole, labelled on both sides, so it works on
// either half of the reversible board. Solder the wires flush: the pad sits only ~2 mm above the PCB,
// so there is no room for header pins on the top side.
const PINS = ['RDY', 'SDA', 'GND', 'VDD', 'SCL', 'RST']
const params = {designator: 'TP'}
PINS.forEach(n => params[n] = {type: 'net', value: undefined})

module.exports = {
  params,
  body: p => {
    const x = i => (-6.35 + 2.54 * i).toFixed(2)
    const pads = PINS.map((n, i) =>
      `(pad ${i + 1} thru_hole ${i == 0 ? 'rect' : 'circle'} (at ${x(i)} 0 ${p.r}) (size 1.7 1.7) (drill 1.0) (layers *.Cu *.Mask) ${p[n]})`)
    const labels = (layer, mirror) => PINS.map((n, i) =>
      `(fp_text user ${n} (at ${x(i)} -2.2 ${p.r + 90}) (layer ${layer}) (effects (font (size 0.8 0.8) (thickness 0.12)) (justify ${mirror ? 'right mirror' : 'left'})))`)
    return `
    (module TPS43_Header_Reversible (layer F.Cu) (tedit 0)
      ${p.at}
      (fp_text reference "${p.ref}" (at 0 2.2) (layer F.SilkS) ${p.ref_hide} (effects (font (size 1 1) (thickness 0.15))))
      (fp_text value "" (at 0 0) (layer F.SilkS) hide (effects (font (size 1 1) (thickness 0.15))))
      (fp_text user TRACKPAD (at 0 2.2 ${p.r}) (layer F.SilkS) (effects (font (size 0.8 0.8) (thickness 0.12))))
      (fp_text user TRACKPAD (at 0 2.2 ${p.r}) (layer B.SilkS) (effects (font (size 0.8 0.8) (thickness 0.12)) (justify mirror)))
      ${labels('F.SilkS', false).join('\n      ')}
      ${labels('B.SilkS', true).join('\n      ')}
      ${pads.join('\n      ')}
    )`
  }
}
