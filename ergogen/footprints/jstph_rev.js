// JST-PH 2-pin side-entry (S2B-PH-K), through-hole, fits from either side of a reversible board.
// BAT+ is the square middle hole; GND is on both outer holes. Mounting the connector from the other
// side mirrors its pins, so the GND pin just lands in the other outer hole and polarity stays right.
// Fit it with the battery's + lead in the middle hole and the plug entry facing the battery bay.
module.exports = {
  params: {
    designator: 'JST',
    pos: undefined,
    neg: undefined
  },
  body: p => `
    (module JST_PH_S2B-PH-K_Reversible (layer F.Cu) (tedit 58D3FE32)
      ${p.at}
      (fp_text reference "${p.ref}" (at 0 0) (layer F.SilkS) ${p.ref_hide} (effects (font (size 1.27 1.27) (thickness 0.15))))
      (fp_text value "" (at 0 0) (layer F.SilkS) hide (effects (font (size 1.27 1.27) (thickness 0.15))))
      (fp_text user "+" (at 0 -1.7 ${p.r}) (layer F.SilkS) (effects (font (size 1 1) (thickness 0.15))))
      (fp_text user "+" (at 0 -1.7 ${p.r}) (layer B.SilkS) (effects (font (size 1 1) (thickness 0.15)) (justify mirror)))
      (pad 1 thru_hole rect (at 0 0 ${p.r}) (size 1.2 1.7) (drill 0.75) (layers *.Cu *.Mask) ${p.pos})
      (pad 2 thru_hole oval (at -2 0 ${p.r}) (size 1.2 1.7) (drill 0.75) (layers *.Cu *.Mask) ${p.neg})
      (pad 2 thru_hole oval (at 2 0 ${p.r}) (size 1.2 1.7) (drill 0.75) (layers *.Cu *.Mask) ${p.neg})
    )`
}
