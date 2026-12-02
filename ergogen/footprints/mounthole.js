// M2 mounting hole (2.2 mm) with a plated ring on both sides and no net, like KiCad's MountingHole_2.2mm_M2_Pad:
// the brass standoff underneath and the case boss on top press on bare copper that no track can come near.
module.exports = {
  params: {designator: 'H'},
  body: p => `
    (module MountingHole_M2_Pad (layer F.Cu) (tedit 0)
      ${p.at}
      (fp_text reference "${p.ref}" (at 0 0) (layer F.SilkS) hide (effects (font (size 1 1) (thickness 0.15))))
      (fp_text value "" (at 0 0) (layer F.SilkS) hide (effects (font (size 1 1) (thickness 0.15))))
      (pad 1 thru_hole circle (at 0 0) (size 4.8 4.8) (drill 2.2) (layers *.Cu *.Mask))
    )`
}
