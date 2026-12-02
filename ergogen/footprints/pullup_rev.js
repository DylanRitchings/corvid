// Optional 0805 SMD resistor with pads on BOTH sides (reversible board): leave it empty, or fit one 4.7 kΩ
// on whichever side faces down. Used as an I2C pull-up (signal -> VDD) for the trackpad.
const side = (L, p) => `
      (pad 1 smd rect (at -1 0 ${p.r}) (size 1.2 1.4) (layers ${L}.Cu ${L}.Paste ${L}.Mask) ${p.from})
      (pad 2 smd rect (at 1 0 ${p.r}) (size 1.2 1.4) (layers ${L}.Cu ${L}.Paste ${L}.Mask) ${p.to})`

module.exports = {
  params: {
    designator: 'R',
    from: undefined,
    to: undefined
  },
  body: p => `
    (module R_0805_Reversible (layer F.Cu) (tedit 0)
      ${p.at}
      (fp_text reference "${p.ref}" (at 0 0) (layer F.SilkS) ${p.ref_hide} (effects (font (size 1 1) (thickness 0.15))))
      (fp_text value "" (at 0 0) (layer F.SilkS) hide (effects (font (size 1 1) (thickness 0.15))))
      (fp_text user "4k7" (at 0 -1.5 ${p.r}) (layer F.SilkS) (effects (font (size 0.8 0.8) (thickness 0.12))))
      (fp_text user "4k7" (at 0 -1.5 ${p.r}) (layer B.SilkS) (effects (font (size 0.8 0.8) (thickness 0.12)) (justify mirror)))
      ${side('B', p)}
      ${side('F', p)}
    )`
}
