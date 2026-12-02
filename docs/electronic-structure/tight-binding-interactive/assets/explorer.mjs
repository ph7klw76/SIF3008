import { bandEdges, dispersion, groupVelocity } from './tight-binding.mjs';

const form = document.querySelector('.controls');
const sliders = Array.from(form.querySelectorAll('input[type="range"]'));
const canvas = document.querySelector('#dispersion');
const ctx = canvas.getContext('2d');
const color = { ink: '#354a48', grid: '#dbe6df', accent: '#126254', marker: '#a44416' };
const spanFormat = new Intl.NumberFormat('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 3 });

function draw({ t, epsilon, q, t2 }) {
  const { width, height } = canvas.getBoundingClientRect();
  if (!ctx || width === 0 || height === 0) return;
  const ratio = Math.min(window.devicePixelRatio || 1, 3);
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  ctx.scale(ratio, ratio);

  const left = 54;
  const right = width - 19;
  const top = 30;
  const bottom = height - 39;
  const x = angle => left + (angle / Math.PI + 1) * (right - left) / 2;
  const y = energy => top + (8 - energy) * (bottom - top) / 16;
  ctx.font = '13px system-ui';
  ctx.fillStyle = color.ink;
  ctx.fillText('E (eV)', 5, 14);
  ctx.strokeStyle = color.grid;
  ctx.lineWidth = 1;

  for (let energy = -8; energy <= 8; energy += 4) {
    ctx.beginPath();
    ctx.moveTo(left, y(energy));
    ctx.lineTo(right, y(energy));
    ctx.stroke();
    ctx.textAlign = 'right';
    ctx.fillText(String(energy).replace('-', '−'), left - 8, y(energy) + 4);
  }
  for (const [fraction, label] of [[-1, '−π'], [-.5, '−π/2'], [0, '0'], [.5, 'π/2'], [1, 'π']]) {
    const at = x(fraction * Math.PI);
    ctx.beginPath();
    ctx.moveTo(at, top);
    ctx.lineTo(at, bottom);
    ctx.stroke();
    ctx.textAlign = 'center';
    ctx.fillText(label, at, bottom + 18);
  }
  ctx.fillText('q = ka', (left + right) / 2, height - 3);

  ctx.strokeStyle = color.ink;
  ctx.setLineDash([4, 4]);
  ctx.beginPath();
  ctx.moveTo(left, y(epsilon));
  ctx.lineTo(right, y(epsilon));
  ctx.stroke();
  ctx.setLineDash([]);

  ctx.strokeStyle = color.accent;
  ctx.lineWidth = 3;
  ctx.beginPath();
  for (let i = 0; i <= 240; i += 1) {
    const angle = Math.PI * (i / 120 - 1);
    ctx.lineTo(x(angle), y(dispersion(angle, t, epsilon, t2)));
  }
  ctx.stroke();
  ctx.fillStyle = color.marker;
  ctx.beginPath();
  ctx.arc(x(q), y(dispersion(q, t, epsilon, t2)), 5, 0, 2 * Math.PI);
  ctx.fill();
}

function update() {
  const [t, epsilon, qFraction, a, t2] = sliders.map(input => input.valueAsNumber);
  const q = qFraction * Math.PI;
  const units = [' eV', ' eV', '', ' Å', ' eV'];
  sliders.forEach((input, i) => {
    const value = input.valueAsNumber.toFixed(2) + units[i];
    document.querySelector(`#${input.id}-value`).textContent = value;
    input.setAttribute('aria-valuetext', value);
  });
  const [minimum, maximum] = bandEdges(t, epsilon, t2);
  const velocity = Math.round(groupVelocity(q, t, a, t2)) || 0;
  document.querySelector('#bandwidth').textContent = `${spanFormat.format(maximum - minimum)} eV`;
  document.querySelector('#energy').textContent = `${dispersion(q, t, epsilon, t2).toFixed(2)} eV`;
  document.querySelector('#velocity').textContent = `${velocity.toLocaleString('en-US')} m/s`;
  draw({ t, epsilon, q, t2 });
}

form.addEventListener('input', update);
form.addEventListener('reset', () => requestAnimationFrame(update));
form.querySelectorAll('[data-preset]').forEach(button => {
  button.addEventListener('click', () => {
    form.reset();
    form.elements.hopping.value = button.dataset.preset === 'atomic' ? '0' : '2';
    update();
  });
});
new ResizeObserver(update).observe(canvas);
update();
