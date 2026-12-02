const assert = require('node:assert/strict');
const path = require('node:path');

const lesson = path.join(__dirname, '..', 'docs', 'magnetism', 'magnetic-free-energy-interactive');
const model = require(path.join(lesson, 'assets', 'model.js'));
const fixture = require(path.join(lesson, 'lab', 'model-parity.json'));
let maxMotionError = 0;
let maxLandscapeError = 0;
let comparisons = 0;

for (const {damping, thetaDegrees, samples} of fixture.trajectory) {
  for (const {tau, m, energy} of samples) {
    const actual = model.axial(tau, damping, thetaDegrees);
    const difference = Math.hypot(...actual.m.map((component, index) => component - m[index]));
    const error = Math.max(difference, Math.abs(actual.energy - energy));
    maxMotionError = Math.max(maxMotionError, error);
    comparisons++;
    assert.ok(error < 2e-9, `Trajectory mismatch at α=${damping}, θ₀=${thetaDegrees}°, τ=${tau}`);
  }
}
for (const {h, k, samples} of fixture.landscape) {
  for (const {thetaDegrees, energy} of samples) {
    const error = Math.abs(model.landscape(thetaDegrees, h, k) - energy);
    maxLandscapeError = Math.max(maxLandscapeError, error);
    comparisons++;
    assert.ok(error < 1e-10, `Landscape mismatch at h=${h}, θ=${thetaDegrees}°`);
  }
}
assert.deepEqual(model.reverse(1), {curvature: 0, barrierAngle: null, barrierEnergy: 0});
assert.ok(model.reverse(1.25).curvature < 0);
assert.ok(Math.abs(model.reverse(0.5).barrierAngle - 120) < 1e-10);
assert.ok(Math.abs(model.reverse(0.5).barrierEnergy - 0.125) < 1e-10);
console.log(`Browser/Python agreement in ${comparisons} plotted states. Worst errors ${maxMotionError.toExponential(3)} in motion and ${maxLandscapeError.toExponential(3)} in the energy landscape.`);
