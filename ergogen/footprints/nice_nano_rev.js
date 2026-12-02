// Pro Micro / nice!nano for a reversible board (same pad geometry as ergogen's promicro).
// Each pad has its own net param, because on the flipped half every pad meets the pin of the
// opposite row: R1..R12 = RAW-side row, L1..L12 = TX-side row, both numbered from the USB end.
// Defaults are the Pro Micro pin names as seen by the left (as-drawn) build.
// The nano hangs UNDER the PCB with its chips facing the PCB (pins out of the chip side, as the user's are
// soldered), which puts the RAW row at -y; ergogen's promicro (chips facing away) has it at +y.
const R = ['RAW', 'GND', 'RST', 'VCC', 'P21', 'P20', 'P19', 'P18', 'P15', 'P14', 'P16', 'P10']
const L = ['P1', 'P0', 'GND', 'GND', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9']
const params = {designator: 'MCU'}
R.forEach((n, i) => params[`R${i + 1}`] = {type: 'net', value: n})
L.forEach((n, i) => params[`L${i + 1}`] = {type: 'net', value: n})

module.exports = {
  params,
  body: p => {
    const pad = (row, i, y) => {
      const shape = i == 0 ? 'rect' : 'circle'
      return `(pad ${row == 'R' ? i + 1 : i + 13} thru_hole ${shape} (at ${(-13.97 + 2.54 * i).toFixed(2)} ${y} ${p.r}) (size 1.7526 1.7526) (drill 1.0922) (layers *.Cu *.Mask) ${p[row + (i + 1)]})`
    }
    const silk = (layer, mirror) => `
      (fp_line (start -17.78 8.89) (end 15.24 8.89) (layer ${layer}) (width 0.15))
      (fp_line (start 15.24 8.89) (end 15.24 -8.89) (layer ${layer}) (width 0.15))
      (fp_line (start 15.24 -8.89) (end -17.78 -8.89) (layer ${layer}) (width 0.15))
      (fp_line (start -17.78 -8.89) (end -17.78 8.89) (layer ${layer}) (width 0.15))
      (fp_text user USB (at -16.3 0 ${p.r + 90}) (layer ${layer}) (effects (font (size 1 1) (thickness 0.15))${mirror}))`
    const pads = []
    for (let i = 0; i < 12; i++) pads.push(pad('R', i, -7.62), pad('L', i, 7.62))
    return `
      (module NiceNano_Reversible (layer F.Cu) (tedit 5B307E4C)
      ${p.at}
      (fp_text reference "${p.ref}" (at 0 0) (layer F.SilkS) ${p.ref_hide} (effects (font (size 1.27 1.27) (thickness 0.15))))
      (fp_text value "" (at 0 0) (layer F.SilkS) hide (effects (font (size 1.27 1.27) (thickness 0.15))))
      ${silk('F.SilkS', '')}
      ${silk('B.SilkS', ' (justify mirror)')}
      ${pads.join('\n      ')}
      )`
  }
}
