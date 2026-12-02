const HBAR_EV_S = 6.582119569e-16;
const ANGSTROM_M = 1e-10;

export function dispersion(q, t, epsilon, t2) {
  return epsilon - 2 * t * Math.cos(q) - 2 * t2 * Math.cos(2 * q);
}

export function groupVelocity(q, t, a, t2) {
  return (2 * t * Math.sin(q) + 4 * t2 * Math.sin(2 * q)) * a * ANGSTROM_M / HBAR_EV_S;
}

export function bandEdges(t, epsilon, t2) {
  const stationaryPoints = [0, Math.PI];
  if (t2 !== 0 && Math.abs(t / (4 * t2)) < 1) {
    stationaryPoints.push(Math.acos(-t / (4 * t2)));
  }
  const energies = stationaryPoints.map(q => dispersion(q, t, epsilon, t2));
  return [Math.min(...energies), Math.max(...energies)];
}
