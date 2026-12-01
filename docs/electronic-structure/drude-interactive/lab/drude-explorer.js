// The inputs use lecture units. The transport and Fermi calculations use SI.
const E_CHARGE = 1.602176634e-19;
const HBAR = 6.62607015e-34 / (2 * Math.PI);
const K_B = 1.380649e-23;
const M_E = 9.1093837139e-31;
const DEFAULTS = {tauFs: 25, frequencyThz: 6.4, density28: 8.5};

function checkInput(value, name, minimum, allowMinimum = false) {
  if (!Number.isFinite(value) || value < minimum || (!allowMinimum && value === minimum)) {
    throw new RangeError(`${name} is outside its physical domain.`);
  }
  return value;
}

export function stepFraction(timeOverTau) {
  if (!Number.isFinite(timeOverTau)) throw new RangeError('Time must be finite.');
  return -Math.expm1(-Math.max(0, timeOverTau));
}

export function acResponse(omegaTau) {
  checkInput(omegaTau, 'Angular frequency times relaxation time', 0, true);
  return {relativeAmplitude: 1 / Math.hypot(1, omegaTau), lagDegrees: Math.atan(omegaTau) * 180 / Math.PI};
}

export function calculateDrude({tauFs, frequencyThz, density28}) {
  const tau = checkInput(tauFs, 'Relaxation time', 0) * 1e-15;
  const omega = 2 * Math.PI * checkInput(frequencyThz, 'Frequency', 0, true) * 1e12;
  const density = checkInput(density28, 'Electron density', 0) * 1e28;
  const omegaTau = omega * tau;
  const conductivity = density * E_CHARGE ** 2 * tau / M_E;
  const kF = Math.cbrt(3 * Math.PI ** 2 * density);
  const pF = HBAR * kF;
  const fermiEnergy = pF ** 2 / (2 * M_E);
  return {
    omegaTau,
    conductivity,
    resistivity: 1 / conductivity,
    halfPowerThz: 1 / (2 * Math.PI * tau) / 1e12,
    fermiRadiusInvNm: kF * 1e-9,
    fermiEnergyEv: fermiEnergy / E_CHARGE,
    fermiTemperatureK: fermiEnergy / K_B,
    ...acResponse(omegaTau),
  };
}

function drawResponse(canvas, domain, horizontalLabel, curve, marker) {
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  if (!width || !height) return;
  const pixelRatio = Math.min(2, window.devicePixelRatio || 1);
  canvas.width = Math.round(width * pixelRatio);
  canvas.height = Math.round(height * pixelRatio);
  const context = canvas.getContext('2d');
  if (!context) return;
  context.scale(pixelRatio, pixelRatio);
  const left = 32;
  const right = width - 12;
  const top = 13;
  const bottom = height - 40;
  const x = value => left + value / domain * (right - left);
  const y = value => bottom - value * (bottom - top);
  const fg = getComputedStyle(canvas).color;
  const accent = getComputedStyle(canvas).getPropertyValue('--drude-accent').trim() || '#1a728d';
  context.font = '12px system-ui, sans-serif';
  context.fillStyle = fg;
  context.strokeStyle = fg;
  context.lineWidth = 1;
  context.textAlign = 'right';
  context.textBaseline = 'middle';
  for (const fraction of [0, 0.5, 1]) {
    context.globalAlpha = 0.25;
    context.beginPath();
    context.moveTo(left, y(fraction));
    context.lineTo(right, y(fraction));
    context.stroke();
    context.globalAlpha = 1;
    context.fillText(String(fraction), left - 6, y(fraction));
  }
  context.textAlign = 'center';
  for (let index = 0; index <= 4; index += 1) {
    const tick = domain * index / 4;
    context.fillText(String(tick), x(tick), bottom + 13);
  }
  context.fillText(horizontalLabel, (left + right) / 2, height - 9);
  context.lineWidth = 2.5;
  context.strokeStyle = accent;
  context.beginPath();
  for (let index = 0; index <= 120; index += 1) {
    const parameter = domain * index / 120;
    if (index === 0) context.moveTo(x(parameter), y(curve(parameter)));
    else context.lineTo(x(parameter), y(curve(parameter)));
  }
  context.stroke();
  context.globalAlpha = 0.75;
  context.setLineDash([4, 3]);
  context.lineWidth = 1;
  context.beginPath();
  context.moveTo(x(marker), bottom);
  context.lineTo(x(marker), y(curve(marker)));
  context.stroke();
  context.setLineDash([]);
  context.globalAlpha = 1;
  context.fillStyle = fg;
  context.beginPath();
  context.arc(x(marker), y(curve(marker)), 4, 0, 2 * Math.PI);
  context.fill();
}

const template = `
  <p class="drude-lab-prompt">Hold the density and frequency fixed, then increase the relaxation time. Compare the steady conductivity with the fraction of current that follows the alternating field.</p>
  <form class="drude-controls">
    <label>Relaxation time τ <output data-value="tauFs"></output>
      <input name="tauFs" type="range" min="5" max="100" value="25" step="1" aria-label="Relaxation time in femtoseconds">
    </label>
    <label>Driving frequency <output data-value="frequencyThz"></output>
      <input name="frequencyThz" type="range" min="0" max="24" value="6.4" step="0.1" aria-label="Driving frequency in terahertz">
    </label>
    <label>Electron density n <output data-value="density28"></output>
      <input name="density28" type="range" min="0.5" max="20" value="8.5" step="0.5" aria-label="Electron density in units of ten to the twenty-eighth per cubic metre">
    </label>
    <button type="reset">Reset example</button>
  </form>
  <div class="drude-plots">
    <figure><figcaption>Step response · fraction of steady current</figcaption><canvas data-plot="step" role="img"></canvas></figure>
    <figure><figcaption>AC response · current amplitude relative to DC</figcaption><canvas data-plot="ac" role="img"></canvas></figure>
  </div>
  <dl class="drude-metrics">
    <div><dt>DC conductivity</dt><dd data-result="conductivity"></dd></div>
    <div><dt>AC current amplitude</dt><dd data-result="relativeAmplitude"></dd></div>
    <div><dt>Current phase lag</dt><dd data-result="lagDegrees"></dd></div>
    <div><dt>Half-power frequency</dt><dd data-result="halfPowerThz"></dd></div>
    <div><dt>Fermi radius</dt><dd data-result="fermiRadiusInvNm"></dd></div>
    <div><dt>Fermi energy</dt><dd data-result="fermiEnergyEv"></dd></div>
  </dl>
  <p class="drude-lab-prompt">Set the density control to 8.5 and then 17.0 in units of 10²⁸ m⁻³. Record how much the conductivity, Fermi radius and Fermi energy change.</p>
  <p class="drude-lab-note">The model uses a free electron mass, one carrier species, and a constant relaxation time. The densities and frequencies are illustrative.</p>
`;

export function mountDrudeExplorer(host) {
  if (!host) throw new TypeError('The Drude explorer requires a container.');
  host.setAttribute('data-drude-explorer', '');
  host.innerHTML = template;
  const form = host.querySelector('form');
  const stepPlot = host.querySelector('[data-plot="step"]');
  const acPlot = host.querySelector('[data-plot="ac"]');
  const fieldNames = Object.keys(DEFAULTS);
  const units = {tauFs: 'fs', frequencyThz: 'THz', density28: '× 10²⁸ m⁻³'};

  function update() {
    const params = {};
    for (const name of fieldNames) {
      const input = form.elements.namedItem(name);
      params[name] = Number(input.value);
      const display = `${params[name]} ${units[name]}`;
      host.querySelector(`[data-value="${name}"]`).textContent = display;
      input.setAttribute('aria-valuetext', display);
    }
    const result = calculateDrude(params);
    const formatted = {
      conductivity: `${(result.conductivity / 1e7).toFixed(2)} × 10⁷ S/m`,
      relativeAmplitude: `${(100 * result.relativeAmplitude).toFixed(1)}% of DC`,
      lagDegrees: `${result.lagDegrees.toFixed(1)}°`,
      halfPowerThz: `${result.halfPowerThz.toFixed(2)} THz`,
      fermiRadiusInvNm: `${result.fermiRadiusInvNm.toFixed(2)} nm⁻¹`,
      fermiEnergyEv: `${result.fermiEnergyEv.toFixed(2)} eV`,
    };
    for (const [name, value] of Object.entries(formatted)) {
      host.querySelector(`[data-result="${name}"]`).textContent = value;
    }
    stepPlot.setAttribute('aria-label', `Current rises from zero after the field switches on. At ${params.tauFs} femtoseconds it reaches 63.2 percent of its steady value.`);
    acPlot.setAttribute('aria-label', `Amplitude falls with frequency. At ${params.frequencyThz} terahertz it is ${formatted.relativeAmplitude}, and the current lags by ${formatted.lagDegrees}.`);
    drawResponse(stepPlot, 200, 'Time (fs)', time => stepFraction(time / params.tauFs), params.tauFs);
    drawResponse(acPlot, 24, 'Frequency (THz)', frequency => acResponse(2 * Math.PI * frequency * params.tauFs * 1e-3).relativeAmplitude, params.frequencyThz);
  }

  form.addEventListener('input', update);
  form.addEventListener('reset', () => requestAnimationFrame(update));
  const plotResize = new ResizeObserver(update);
  plotResize.observe(host.querySelector('.drude-plots'));
  update();
}
