/* Browser version of the exact axial-field and uniaxial limits of lab/macrospin_model.py. */
const MagneticModel = (() => {
  const radians = Math.PI / 180;
  const timeEnd = 12;

  function axial(tau, damping, thetaDegrees) {
    const initialZ = Math.cos(thetaDegrees * radians);
    const z = Math.abs(initialZ) === 1 ? initialZ : Math.tanh(Math.atanh(initialZ) + damping * tau);
    const radius = Math.sqrt((1 - z) * (1 + z));
    return {m: [radius * Math.cos(tau), radius * Math.sin(tau), z], energy: -z};
  }

  function landscape(thetaDegrees, h, k = 0.5) {
    const theta = thetaDegrees * radians;
    return k * Math.sin(theta) ** 2 - h * Math.cos(theta);
  }

  function reverse(h) {
    const curvature = 1 - h;
    if (curvature <= 0) return {curvature, barrierAngle: null, barrierEnergy: 0};
    const barrierAngle = Math.acos(-h) / radians;
    return {curvature, barrierAngle, barrierEnergy: landscape(barrierAngle, h) - landscape(180, h)};
  }

  return {axial, landscape, reverse, radians, timeEnd};
})();

if (typeof module === 'object') module.exports = MagneticModel;
