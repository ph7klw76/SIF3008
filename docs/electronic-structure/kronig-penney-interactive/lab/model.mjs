// Browser port of lab/model.py. Both solvers bracket each indexed band separately.
const PI = Math.PI;
const HBAR = 6.62607015e-34 / (2 * PI);
const ELECTRON_MASS = 9.1093837139e-31;
const JOULES_PER_EV = 1.602176634e-19;

export function energyScaleEV(periodNm) {
  if (!Number.isFinite(periodNm) || periodNm <= 0) throw new RangeError('The lattice period must be finite and positive.');
  const scale = (HBAR / (periodNm * 1e-9)) ** 2 / (2 * ELECTRON_MASS * JOULES_PER_EV);
  if (!Number.isFinite(scale) || scale <= 0) throw new RangeError('The lattice period is outside the floating-point range.');
  return scale;
}

function bisect(residual, left, right, increasing) {
  for (let step = 0; step < 96; step += 1) {
    const middle = left + (right - left) / 2;
    if (middle === left || middle === right) break;
    const value = residual(middle);
    if (value === 0) return middle;
    if ((value < 0) === increasing) left = middle;
    else right = middle;
  }
  return left + (right - left) / 2;
}

export function bandEdgesX(strength, index) {
  if (!Number.isFinite(strength) || strength < 0) throw new RangeError('P must be finite and nonnegative.');
  if (!Number.isInteger(index) || index < 0) throw new RangeError('A band index is a nonnegative integer.');
  const start = index * PI;
  const upperEdge = (index + 1) * PI;
  if (strength === 0) return [start, upperEdge];
  const residual = (offset) => (start + offset) * Math.sin(offset / 2) - strength * Math.cos(offset / 2);
  const upperBracket = index === 0 ? Math.sqrt(strength) * Math.sqrt(2) : strength * (2 / start);
  return [start + bisect(residual, 0, Math.min(PI, upperBracket), true), upperEdge];
}

export function dispersionX(phase, strength, index) {
  if (!Number.isFinite(phase) || Math.abs(phase) > PI) throw new RangeError('The Bloch phase is outside the first Brillouin zone.');
  const [lower, upper] = bandEdgesX(strength, index);
  const localPhase = index % 2 === 0 ? Math.abs(phase) : PI - Math.abs(phase);
  if (localPhase === 0) return lower;
  if (localPhase === PI) return upper;
  const start = index * PI;
  if (strength === 0) return start + localPhase;
  const target = Math.cos(localPhase);
  const residual = (x) => Math.cos(x - start) + strength * Math.sin(x - start) / x - target;
  return bisect(residual, lower, upper, false);
}
