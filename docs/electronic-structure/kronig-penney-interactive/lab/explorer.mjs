import { bandEdgesX, dispersionX, energyScaleEV } from './model.mjs';

const strength = document.querySelector('#strength');
const spacing = document.querySelector('#spacing');
const canvas = document.querySelector('#bands');
const strengthOutput = document.querySelector('#strength-output');
const spacingOutput = document.querySelector('#spacing-output');
const gapFields = ['#first-edge', '#second-edge', '#gap-value'].map((selector) => document.querySelector(selector));
const presets = [...document.querySelectorAll('[data-strength]')];
const steps = 120;
const phases = Array.from({ length: steps + 1 }, (_, index) => Math.PI * (2 * index / steps - 1));

function tickStep(maximum) {
  const rawStep = maximum / 4;
  const power = 10 ** Math.floor(Math.log10(rawStep));
  const unit = rawStep / power;
  return (unit <= 1 ? 1 : unit <= 2 ? 2 : unit <= 5 ? 5 : 10) * power;
}

function drawBands(data, firstEdge, secondEdge, maximum) {
  const ctx = canvas.getContext('2d');
  const { width, height } = canvas.getBoundingClientRect();
  if (!ctx || width === 0 || height === 0) return;
  const ratio = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);

  const area = { left: 42, right: width - 17, top: 28, bottom: height - 41 };
  const step = tickStep(maximum);
  const top = step * Math.ceil(maximum / step - Number.EPSILON);
  const x = (phase) => area.left + (phase + Math.PI) / (2 * Math.PI) * (area.right - area.left);
  const y = (energy) => area.bottom - energy / top * (area.bottom - area.top);

  ctx.font = '13px system-ui, sans-serif';
  ctx.lineWidth = 1;
  ctx.fillStyle = '#e1eee6';
  ctx.fillRect(area.left, y(secondEdge), area.right - area.left, y(firstEdge) - y(secondEdge));
  ctx.fillStyle = '#425957';
  ctx.textAlign = 'right';
  ctx.textBaseline = 'middle';
  for (let tick = 0; tick <= Math.round(top / step); tick += 1) {
    const energy = tick * step;
    const line = y(energy);
    ctx.strokeStyle = '#d5e1d9';
    ctx.beginPath();
    ctx.moveTo(area.left, line);
    ctx.lineTo(area.right, line);
    ctx.stroke();
    ctx.fillText(energy.toFixed(step < 1 ? 1 : 0), area.left - 8, line);
  }

  ctx.strokeStyle = '#425957';
  ctx.beginPath();
  ctx.moveTo(area.left, area.top);
  ctx.lineTo(area.left, area.bottom);
  ctx.lineTo(area.right, area.bottom);
  ctx.stroke();
  ctx.textAlign = 'left';
  ctx.fillText('E (eV)', area.left, 12);
  ctx.textAlign = 'center';
  [-Math.PI, 0, Math.PI].forEach((phase, index) => {
    const tick = x(phase);
    ctx.fillText(['−π', '0', '+π'][index], tick, area.bottom + 14);
  });
  ctx.fillText('ka', x(0), height - 9);

  data.forEach((band, index) => {
    ctx.strokeStyle = ['#097367', '#9b4019'][index];
    ctx.lineWidth = 2.75;
    ctx.setLineDash(index === 0 ? [] : [7, 4]);
    ctx.beginPath();
    ctx.moveTo(x(phases[0]), y(band[0]));
    band.slice(1).forEach((energy, point) => ctx.lineTo(x(phases[point + 1]), y(energy)));
    ctx.stroke();
  });
  ctx.setLineDash([]);
}

function refresh() {
  const p = Number(strength.value);
  const period = Number(spacing.value);
  const scale = energyScaleEV(period);
  const [secondStart, secondEnd] = bandEdgesX(p, 1);
  const firstEdge = scale * bandEdgesX(p, 0)[1] ** 2;
  const secondEdge = scale * secondStart ** 2;
  const bandValues = [0, 1].map((index) => phases.map((phase) => scale * dispersionX(phase, p, index) ** 2));
  strengthOutput.value = String(p);
  spacingOutput.value = `${period.toFixed(2)} nm`;
  [firstEdge, secondEdge, secondEdge - firstEdge].forEach((energy, index) => {
    gapFields[index].textContent = `${energy.toFixed(3)} eV`;
  });
  presets.forEach((button) => button.setAttribute('aria-pressed', String(Number(button.dataset.strength) === p)));
  drawBands(bandValues, firstEdge, secondEdge, scale * secondEnd ** 2);
}

strength.addEventListener('input', refresh);
spacing.addEventListener('input', refresh);
presets.forEach((button) => button.addEventListener('click', () => {
  strength.value = button.dataset.strength;
  refresh();
}));
new ResizeObserver(refresh).observe(canvas);
refresh();
