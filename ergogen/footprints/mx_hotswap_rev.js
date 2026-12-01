// MX switch with Kailh MX hot-swap socket pads on both sides (reversible board).
// Same as ergogen's mx with hotswap + reverse, except pad 2 is 2.0 mm tall (not 2.5) and moved 0.25 mm
// outward so it clears the mirrored side's pin hole (ergogen's version overlaps it). The two 3 mm
// socket holes of each side still overlap the other side's, as on every reversible MX hot-swap board.
module.exports = {
  params: {
    designator: 'S',
    from: undefined,
    to: undefined
  },
  body: p => {
    const side = (s, L) => `
      (pad "" np_thru_hole circle (at ${s * 2.54} -5.08) (size 3 3) (drill 3) (layers *.Cu *.Mask))
      (pad "" np_thru_hole circle (at ${-s * 3.81} -2.54) (size 3 3) (drill 3) (layers *.Cu *.Mask))
      (pad 1 smd rect (at ${-s * 7.085} -2.54 ${p.r}) (size 2.55 2.5) (layers ${L}.Cu ${L}.Paste ${L}.Mask) ${p.from})
      (pad 2 smd rect (at ${s * 5.842} -5.33 ${p.r}) (size 2.55 2.0) (layers ${L}.Cu ${L}.Paste ${L}.Mask) ${p.to})`
    return `
      (module MX_Hotswap_Reversible (layer F.Cu) (tedit 5DD4F656)
      ${p.at}
      (fp_text reference "${p.ref}" (at 0 0) (layer F.SilkS) ${p.ref_hide} (effects (font (size 1.27 1.27) (thickness 0.15))))
      (fp_text value "" (at 0 0) (layer F.SilkS) hide (effects (font (size 1.27 1.27) (thickness 0.15))))
      (pad "" np_thru_hole circle (at 0 0) (size 3.9878 3.9878) (drill 3.9878) (layers *.Cu *.Mask))
      (pad "" np_thru_hole circle (at 5.08 0) (size 1.7018 1.7018) (drill 1.7018) (layers *.Cu *.Mask))
      (pad "" np_thru_hole circle (at -5.08 0) (size 1.7018 1.7018) (drill 1.7018) (layers *.Cu *.Mask))
      ${side(1, 'B')}
      ${side(-1, 'F')}
      )`
  }
}
