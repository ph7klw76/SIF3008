const PI = Math.PI;
const AXIS_POINTS = 180;
const BIN_COUNT = 129;
const DEFAULTS = Object.freeze({cellFactor: 2, bondContrast: 0.30, fermiEnergy: 4});
const VERTICES = [[0, 0], [PI, 0], [PI, PI], [0, 0]];
const PATH_TICKS = [0, 1 / (2 + Math.SQRT2), 2 / (2 + Math.SQRT2), 1];

export const chainEnergy = q => -2 * Math.cos(q);
export const squareEnergy = (qx, qy) => 4 - 2 * (Math.cos(qx) + Math.cos(qy));

export function alternatingLevels(q, delta) {
  if (!Number.isFinite(q) || !Number.isFinite(delta) || delta < 0 || delta > 1) {
    throw new RangeError('Use a finite wavevector and 0 ≤ δ ≤ 1.');
  }
  const t1 = 1 + delta;
  const t2 = 1 - delta;
  const magnitude = Math.hypot(t1 + t2 * Math.cos(2 * q), t2 * Math.sin(2 * q));
  return [-magnitude, magnitude];
}

export function squareSpectrum(cellFactor, points = AXIS_POINTS) {
  if (!Number.isInteger(cellFactor) || cellFactor < 1 || cellFactor > 3 ||
      !Number.isInteger(points) || points < cellFactor || points % cellFactor) {
    throw new RangeError('Choose a cell factor from 1 to 3 that divides the number of grid points.');
  }
  const count = points / cellFactor;
  const step = 2 * PI / points;
  const shift = (cellFactor - 1) * count % 2 ? -step / 2 : 0;
  const base = Array.from({length: count}, (_, i) => -PI / cellFactor + (i + 0.5) * step + shift);
  const energies = new Float64Array(points ** 2);
  let index = 0;
  for (let x = 0; x < cellFactor; x++) {
    for (let y = 0; y < cellFactor; y++) {
      for (const qx of base) {
        for (const qy of base) {
          energies[index++] = squareEnergy(qx + 2 * PI * x / cellFactor, qy + 2 * PI * y / cellFactor);
        }
      }
    }
  }
  return energies;
}

const stableEnergy = energy => Math.round(energy * 1e12) / 1e12;

export function energyHistogram(energies, binCount = BIN_COUNT) {
  if (!energies.length || !Number.isInteger(binCount) || binCount < 1) {
    throw new RangeError('Provide energies and a positive bin count.');
  }
  const counts = new Uint32Array(binCount);
  for (const energy of energies) {
    const sample = stableEnergy(energy);
    if (!Number.isFinite(sample) || sample < 0 || sample > 8) throw new RangeError('Energy is outside [0, 8].');
    counts[Math.min(binCount - 1, Math.floor(sample * (binCount / 8)))]++;
  }
  return counts;
}

export function occupiedFraction(energies, level) {
  if (!energies.length || !Number.isFinite(level) || level < 0 || level > 8) {
    throw new RangeError('Choose a Fermi energy between 0 and 8.');
  }
  let stateCount = 0;
  for (const energy of energies) {
    const sample = stableEnergy(energy);
    stateCount += sample < level ? 1 : (sample === level ? 0.5 : 0);
  }
  return stateCount / energies.length;
}

function regularSamples(start, end, segments) {
  return Array.from({length: segments + 1}, (_, i) => start + (end - start) * i / segments);
}

export function symmetryBands(n, pointsPerSegment = 121) {
  const points = VERTICES.slice(0, -1).flatMap((start, index) => {
    const end = VERTICES[index + 1];
    return Array.from({length: pointsPerSegment}, (_, i) => {
      const fraction = i / pointsPerSegment;
      return [PATH_TICKS[index] + (PATH_TICKS[index + 1] - PATH_TICKS[index]) * fraction,
        (start[0] + (end[0] - start[0]) * fraction) / n,
        (start[1] + (end[1] - start[1]) * fraction) / n];
    });
  });
  points.push([1, 0, 0]);
  const bands = [];
  for (let x = 0; x < n; x++) {
    for (let y = 0; y < n; y++) {
      bands.push(points.map(([s, qx, qy]) => [s, squareEnergy(qx + 2 * PI * x / n, qy + 2 * PI * y / n)]));
    }
  }
  return bands;
}

const template = `
  <p>Regroup the uniform square lattice and compare the DOS. Then change the actual hopping in the chain and see whether its gap changes.</p>
  <form class="bf-controls">
    <label>Square cell per side
      <select name="cellFactor">
        <option value="1">1×1 primitive cell</option><option value="2" selected>2×2 supercell</option><option value="3">3×3 supercell</option>
      </select>
    </label>
    <label>Chain bond contrast δ <output data-value="bondContrast"></output>
      <input name="bondContrast" type="range" min="0" max="1" step="0.05" value="0.30" aria-label="Chain bond contrast">
    </label>
    <label>Square Fermi energy <output data-value="fermiEnergy"></output>
      <input name="fermiEnergy" type="range" min="0" max="8" step="0.25" value="4" aria-label="Fermi energy in units of t">
    </label>
    <div class="bf-actions">
      <label><input name="showPath" type="checkbox"> Show path-only histogram</label>
      <button type="reset">Reset example</button>
    </div>
  </form>
  <p class="bf-results" role="status" aria-atomic="true" data-report></p>
  <div class="bf-plots">
    <figure><figcaption>Square-lattice bands · Γ–X–M–Γ</figcaption><canvas data-plot="square" role="img"></canvas>
      <p>The path uses the symmetry points of the chosen reciprocal cell. Some branches coincide along it.</p></figure>
    <figure><figcaption>Square-lattice density of states</figcaption><canvas data-plot="dos" role="img"></canvas>
      <p><span class="bf-line">Solid</span> full-zone DOS · <span class="bf-line bf-dashed">Dashed</span> chosen-cell DOS · dotted path-only histogram when selected.</p></figure>
    <figure><figcaption>Occupied area in the primitive square zone</figcaption><canvas data-plot="filling" role="img"></canvas>
      <p>Shaded states are occupied at zero temperature. The dashed boundary shows the chosen zone.</p></figure>
    <figure><figcaption>Uniform and alternating chains · doubled zone</figcaption><canvas data-plot="chain" role="img"></canvas>
      <p><span class="bf-line">Solid</span> alternating bonds t<sub>1</sub>/t = 1 + δ and t<sub>2</sub>/t = 1 − δ · <span class="bf-line bf-dashed">dashed</span> equal bonds.</p></figure>
  </div>
  <p class="bf-note">Ideal periodic nearest-neighbor models with one orbital per site and one spin species. The DOS uses a uniform 180×180 primitive-equivalent grid and 129 equal energy bins. Each normalized curve has integral one; only full-zone sampling supplies the area weights of the two-dimensional DOS.</p>`;

function surface(canvas, ratioLimit = 2) {
  const {width, height} = canvas.getBoundingClientRect();
  if (!width || !height) return null;
  const ratio = Math.min(ratioLimit, window.devicePixelRatio || 1);
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  const ctx = canvas.getContext('2d');
  if (!ctx) return null;
  ctx.scale(ratio, ratio);
  const styles = getComputedStyle(canvas);
  const palette = {
    ink: styles.color,
    accent: styles.getPropertyValue('--bf-accent').trim(),
    second: styles.getPropertyValue('--bf-secondary').trim(),
    third: styles.getPropertyValue('--bf-third').trim(),
  };
  ctx.font = '12px system-ui, sans-serif';
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';
  return {ctx, width, height, palette};
}

function axes(s, {xs, ys, xName, yName, square = false}) {
  const {ctx, width, height, palette} = s;
  let left = 42;
  let right = width - 19;
  let top = 27;
  let bottom = height - 46;
  if (square) {
    const size = Math.min(right - left, bottom - top);
    left = (width - size) / 2;
    right = left + size;
    top += (bottom - top - size) / 2;
    bottom = top + size;
  }
  const x = value => left + (right - left) * (value - xs[0][0]) / (xs.at(-1)[0] - xs[0][0]);
  const y = value => bottom - (bottom - top) * (value - ys[0][0]) / (ys.at(-1)[0] - ys[0][0]);
  ctx.fillStyle = palette.ink;
  ctx.strokeStyle = palette.ink;
  ctx.textAlign = 'left';
  ctx.fillText(yName, left, 15);
  for (const [value, label] of ys) {
    ctx.globalAlpha = 0.20;
    ctx.beginPath();
    ctx.moveTo(left, y(value));
    ctx.lineTo(right, y(value));
    ctx.stroke();
    ctx.globalAlpha = 1;
    ctx.textAlign = 'right';
    ctx.fillText(label, left - 6, y(value) + 4);
  }
  for (const [value, label] of xs) {
    ctx.globalAlpha = 0.20;
    ctx.beginPath();
    ctx.moveTo(x(value), top);
    ctx.lineTo(x(value), bottom);
    ctx.stroke();
    ctx.globalAlpha = 1;
    ctx.textAlign = 'center';
    ctx.fillText(label, x(value), bottom + 17);
  }
  if (xName) ctx.fillText(xName, (left + right) / 2, bottom + 35);
  return {x, y};
}

function stroke(s, area, points, color, dash = [], width = 2) {
  const {ctx} = s;
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.setLineDash(dash);
  ctx.beginPath();
  points.forEach(([x, y], i) => {
    if (i) ctx.lineTo(area.x(x), area.y(y));
    else ctx.moveTo(area.x(x), area.y(y));
  });
  ctx.stroke();
  ctx.setLineDash([]);
}

function ticks(values) {
  return values.map(value => [value, String(value).replace('-', '−')]);
}

function drawSquare(s, bands) {
  const area = axes(s, {xs: PATH_TICKS.map((x, i) => [x, ['Γ', 'X', 'M', 'Γ'][i]]), ys: ticks([0, 2, 4, 6, 8]), yName: 'E/t'});
  const colors = [s.palette.accent, s.palette.second, s.palette.third];
  bands.forEach((band, i) => stroke(s, area, band, colors[i % colors.length], i >= colors.length ? [5, 4] : [], 2));
}

function stairs(counts, sampleCount) {
  const width = 8 / counts.length;
  return Array.from(counts, (count, i) => {
    const height = count / (sampleCount * width);
    return [[i * width, height], [(i + 1) * width, height]];
  }).flat();
}

function drawDos(s, full, chosen, path) {
  const ymax = path ? 1 : 0.5;
  const area = axes(s, {xs: ticks([0, 2, 4, 6, 8]), ys: ticks([0, ymax / 2, ymax]), xName: 'E/t', yName: 'DOS'});
  stroke(s, area, full, s.palette.accent, [], 3);
  stroke(s, area, chosen, s.palette.second, [7, 5], 1.8);
  if (path) stroke(s, area, path, s.palette.third, [2, 3], 2);
}

function drawFilling(s, level, n) {
  const area = axes(s, {xs: ticks([-1, 0, 1]), ys: ticks([-1, 0, 1]), xName: 'kₓa/π', yName: 'kᵧa/π', square: true});
  const {ctx, palette} = s;
  const curve = regularSamples(-1, 1, 200).map(x => {
    const arg = (4 - level) / 2 - Math.cos(PI * x);
    return [x, Math.acos(Math.max(-1, Math.min(1, arg))) / PI];
  });
  const outline = curve.concat([...curve].reverse().map(([x, y]) => [x, -y]));
  const visible = curve.filter(([x, y]) => y > 0 && y < 1);
  const halfZone = 1 / n;
  if (level > 0) {
    ctx.beginPath();
    outline.forEach(([x, y], index) => {
      if (index === 0) ctx.moveTo(area.x(x), area.y(y));
      else ctx.lineTo(area.x(x), area.y(y));
    });
    ctx.closePath();
    ctx.fillStyle = palette.accent;
    ctx.globalAlpha = 0.24;
    ctx.fill();
    ctx.globalAlpha = 1;
    if (level < 8) {
      const quadrants = [visible.filter(([x]) => x <= 0), visible.filter(([x]) => x >= 0)];
      for (const branch of quadrants) {
        stroke(s, area, branch, palette.accent);
        stroke(s, area, branch.map(([x, y]) => [x, -y]), palette.accent);
      }
    }
  }
  stroke(s, area, [[-halfZone, -halfZone], [halfZone, -halfZone], [halfZone, halfZone],
    [-halfZone, halfZone], [-halfZone, -halfZone]], palette.second, [6, 4]);
}

function drawChain(s, delta) {
  const area = axes(s, {xs: [[-0.5, '−½'], [0, '0'], [0.5, '½']], ys: ticks([-2, -1, 0, 1, 2]),
    xName: 'qa/π', yName: 'E/t'});
  const wavevectors = regularSamples(-0.5, 0.5, 160);
  for (const index of [0, 1]) {
    stroke(s, area, wavevectors.map(q => [q, alternatingLevels(q * PI, delta)[index]]), s.palette.accent, [], 3);
    stroke(s, area, wavevectors.map(q => [q, (index === 0 ? 1 : -1) * chainEnergy(q * PI)]),
      s.palette.second, [6, 4], 1.7);
  }
}

export function mountBandFoldingExplorer(root) {
  if (!root || !root.ownerDocument || root.dataset.bandFoldingReady) return;
  root.dataset.bandFoldingExplorer = '';
  root.dataset.bandFoldingReady = 'true';
  root.innerHTML = template;
  const form = root.querySelector('form');
  const report = root.querySelector('[data-report]');
  const plots = Object.fromEntries([...root.querySelectorAll('[data-plot]')].map(node => [node.dataset.plot, node]));
  const fullSpectrum = squareSpectrum(1);
  const fullBins = energyHistogram(fullSpectrum);
  const fullDos = stairs(fullBins, fullSpectrum.length);
  const pathEnergies = symmetryBands(1)[0].map(([, energy]) => energy);
  const pathDos = stairs(energyHistogram(pathEnergies), pathEnergies.length);
  const cases = new Map();
  let state = DEFAULTS;

  function redraw() {
    const model = cases.get(state.cellFactor);
    const pictures = [
      ['square', s => drawSquare(s, model.bands)],
      ['dos', s => drawDos(s, fullDos, model.dos, state.showPath ? pathDos : null)],
      ['filling', s => drawFilling(s, state.fermiEnergy, state.cellFactor)],
      ['chain', s => drawChain(s, state.bondContrast)],
    ];
    for (const [key, render] of pictures) {
      const s = surface(plots[key]);
      if (s) render(s);
    }
  }

  function update() {
    const cellFactor = Number(form.elements.cellFactor.value);
    const bondContrast = Number(form.elements.bondContrast.value);
    const fermiEnergy = Number(form.elements.fermiEnergy.value);
    state = {cellFactor, bondContrast, fermiEnergy, showPath: form.elements.showPath.checked};
    if (!cases.has(cellFactor)) {
      const spectrum = cellFactor === 1 ? fullSpectrum : squareSpectrum(cellFactor);
      const bins = energyHistogram(spectrum);
      cases.set(cellFactor, {
        bands: symmetryBands(cellFactor),
        dos: stairs(bins, spectrum.length),
        maxBinDifference: Math.max(...bins.map((count, i) => Math.abs(count - fullBins[i]))),
      });
    }
    const branches = cellFactor ** 2;
    const percent = (100 * occupiedFraction(fullSpectrum, fermiEnergy)).toFixed(1);
    const gap = (2 * alternatingLevels(PI / 2, bondContrast)[1]).toFixed(2);
    const difference = cases.get(cellFactor).maxBinDifference;
    root.querySelector('[data-value="bondContrast"]').value = bondContrast.toFixed(2);
    root.querySelector('[data-value="fermiEnergy"]').value = `${fermiEnergy.toFixed(2)}t`;
    report.textContent = `${branches} ${branches === 1 ? 'branch' : 'branches'} per reduced wavevector · Zone area ${branches === 1 ? 'unchanged' : `1/${branches} of primitive`} · Largest DOS bin count difference ${difference} · Occupied ${percent}% · Chain gap ${gap}t`;
    plots.square.setAttribute('aria-label', `Square-lattice dispersion along Gamma, X, M, Gamma, with ${branches} branches.`);
    plots.dos.setAttribute('aria-label', `Normalized density of states. Primitive and chosen cell histogram bin counts differ by at most ${difference}. ${state.showPath ? 'The path-only histogram is also shown.' : ''}`);
    plots.filling.setAttribute('aria-label', `Occupied area is ${percent} percent of the primitive zone at Fermi energy ${fermiEnergy} t.`);
    plots.chain.setAttribute('aria-label', `Folded uniform bands and alternating chain bands. Alternating chain gap is ${gap} t.`);
    redraw();
  }

  form.addEventListener('submit', event => event.preventDefault());
  form.addEventListener('input', update);
  form.addEventListener('reset', () => requestAnimationFrame(update));
  update();
  const observer = new ResizeObserver(redraw);
  for (const plot of Object.values(plots)) observer.observe(plot);
  return () => observer.disconnect();
}
