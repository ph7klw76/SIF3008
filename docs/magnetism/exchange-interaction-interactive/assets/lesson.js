const byId = (id) => document.getElementById(id);
const pairInput = byId('pair-j');
const chainJ = byId('chain-j');
const chainS = byId('chain-s');
const chainK = byId('chain-k');
const pairCanvas = byId('pair-chart');
const chainCanvas = byId('chain-chart');
const tripletColor = '#513d9b';
const singletColor = '#9e3d65';

function signed(value, decimals = 0) {
  const digits = Math.abs(value).toFixed(decimals);
  if (value === 0) return digits;
  return (value < 0 ? '−' : '+') + digits;
}

function readable(value) {
  return String(value).replace('-', '−');
}

function drawAxes(canvas, xLimits, yLimits, xTicks, yTicks, labels) {
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  const ratio = window.devicePixelRatio || 1;
  const context = canvas.getContext('2d');
  if (!context || width === 0 || height === 0) return null;

  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  context.scale(ratio, ratio);
  const frame = { left: 53, right: width - 17, top: 27, bottom: height - 46 };
  const x = (value) => frame.left + (frame.right - frame.left) * (value - xLimits[0]) / (xLimits[1] - xLimits[0]);
  const y = (value) => frame.bottom - (frame.bottom - frame.top) * (value - yLimits[0]) / (yLimits[1] - yLimits[0]);

  function line(x1, y1, x2, y2, color, dash = []) {
    context.beginPath();
    context.setLineDash(dash);
    context.lineWidth = 1;
    context.strokeStyle = color;
    context.moveTo(x(x1), y(y1));
    context.lineTo(x(x2), y(y2));
    context.stroke();
    context.setLineDash([]);
  }

  function series(points, color, dash = []) {
    context.beginPath();
    context.setLineDash(dash);
    context.lineWidth = 2.5;
    context.strokeStyle = color;
    points.forEach(([xValue, yValue], index) => {
      if (index === 0) context.moveTo(x(xValue), y(yValue));
      else context.lineTo(x(xValue), y(yValue));
    });
    context.stroke();
    context.setLineDash([]);
  }

  function dot(xValue, yValue, color) {
    context.beginPath();
    context.arc(x(xValue), y(yValue), 5, 0, 2 * Math.PI);
    context.fillStyle = color;
    context.fill();
    context.strokeStyle = 'white';
    context.lineWidth = 1.5;
    context.stroke();
  }

  context.font = '12px system-ui, sans-serif';
  context.fillStyle = '#595568';
  context.textAlign = 'right';
  context.textBaseline = 'middle';
  for (const tick of yTicks) {
    line(xLimits[0], tick, xLimits[1], tick, tick === 0 ? '#a49caf' : '#e1dbe8');
    context.fillText(readable(tick), frame.left - 8, y(tick));
  }
  context.textAlign = 'center';
  for (const tick of xTicks) {
    line(tick, yLimits[0], tick, yLimits[1], '#ece7f1');
    context.fillText(readable(tick), x(tick), frame.bottom + 17);
  }
  line(xLimits[0], yLimits[0], xLimits[1], yLimits[0], '#a49caf');
  line(xLimits[0], yLimits[0], xLimits[0], yLimits[1], '#a49caf');
  context.fillText(labels.x, (frame.left + frame.right) / 2, height - 9);
  context.textAlign = 'left';
  context.fillText(labels.y, 2, 10);
  return { line, series, dot };
}

function renderPair() {
  const exchange = pairInput.valueAsNumber;
  const { singlet, triplet } = exchangeModel.pairLevels(exchange);
  byId('pair-j-value').textContent = readable(exchange) + ' meV';
  byId('pair-state').textContent = exchange > 0 ? 'Triplet · total spin 1'
    : exchange < 0 ? 'Singlet · total spin 0' : 'Singlet and triplet are degenerate';
  byId('pair-gap').textContent = 'Eₜ − Eₛ = ' + signed(-exchange, exchange % 1 ? 1 : 0) + ' meV';
  byId('pair-singlet').textContent = signed(singlet, 2) + ' meV';
  byId('pair-triplet').textContent = signed(triplet, 2) + ' meV';
  pairCanvas.setAttribute('aria-label', 'Singlet energy rises with J and triplet energy falls with J. The levels cross at zero.');

  const axes = drawAxes(pairCanvas, [-12, 12], [-10, 10], [-12, -6, 0, 6, 12], [-9, -6, -3, 0, 3, 6, 9], { x: 'Exchange J (meV)', y: 'Energy (meV)' });
  if (!axes) return;
  const minimum = exchangeModel.pairLevels(-12);
  const maximum = exchangeModel.pairLevels(12);
  axes.line(exchange, -10, exchange, 10, '#a49caf', [4, 4]);
  axes.series([[-12, minimum.singlet], [12, maximum.singlet]], singletColor, [6, 4]);
  axes.series([[-12, minimum.triplet], [12, maximum.triplet]], tripletColor);
  axes.dot(exchange, singlet, singletColor);
  if (exchange !== 0) axes.dot(exchange, triplet, tripletColor);
}

function renderMagnon() {
  const exchange = chainJ.valueAsNumber;
  const spin = chainS.valueAsNumber;
  const position = chainK.valueAsNumber;
  const energy = exchangeModel.magnonEnergy(exchange, spin, Math.PI * position);
  const bandwidth = exchangeModel.magnonEnergy(exchange, spin, Math.PI);
  byId('chain-j-value').textContent = exchange + ' meV';
  byId('chain-s-value').textContent = {
    '0.5': '½', '1': '1', '1.5': '3/2', '2': '2', '2.5': '5/2',
  }[spin];
  byId('chain-k-value').textContent = position.toFixed(2);
  byId('chain-energy').textContent = energy.toFixed(2) + ' meV';
  byId('chain-width').textContent = 'Bandwidth = ' + bandwidth.toFixed(2) + ' meV';
  chainCanvas.setAttribute('aria-label', bandwidth > 0
    ? 'Magnon energy rises from zero at the zone center to ' + bandwidth.toFixed(2) + ' millielectronvolts at the zone edge.'
    : 'At zero exchange, magnon energy is zero across the zone.');

  const axes = drawAxes(chainCanvas, [0, 1], [0, 126], [0, 0.25, 0.5, 0.75, 1], [0, 30, 60, 90, 120], { x: 'Wavevector ka/π', y: 'Energy ℏω (meV)' });
  if (!axes) return;
  const points = Array.from({ length: 101 }, (_, index) => {
    const q = index / 100;
    return [q, exchangeModel.magnonEnergy(exchange, spin, Math.PI * q)];
  });
  axes.line(position, 0, position, energy, '#a49caf', [4, 4]);
  axes.series(points, tripletColor);
  axes.dot(position, energy, tripletColor);
}

const pairMode = byId('pair-mode');
const magnonMode = byId('magnon-mode');
function switchMode(mode) {
  const pairIsActive = mode === 'pair';
  pairMode.setAttribute('aria-pressed', String(pairIsActive));
  magnonMode.setAttribute('aria-pressed', String(!pairIsActive));
  byId('pair-panel').hidden = !pairIsActive;
  byId('magnon-panel').hidden = pairIsActive;
  if (pairIsActive) renderPair();
  else renderMagnon();
}
pairMode.addEventListener('click', () => switchMode('pair'));
magnonMode.addEventListener('click', () => switchMode('magnon'));
pairInput.addEventListener('input', renderPair);
for (const input of [chainJ, chainS, chainK]) input.addEventListener('input', renderMagnon);
const observer = new ResizeObserver(() => {
  if (byId('pair-panel').hidden) renderMagnon();
  else renderPair();
});
observer.observe(pairCanvas.parentElement);
observer.observe(chainCanvas.parentElement);
renderPair();

const feedbackMessages = {
  sign: {
    correct: 'singlet',
    triplet: 'Try the sign in Eₜ − Eₛ = −J. A negative J gives a positive triplet-minus-singlet gap.',
    singlet: 'Correct. Eₛ = −6 meV and Eₜ = +2 meV, so the singlet lies 8 meV lower.',
    equal: 'Both levels coincide at J = 0. Evaluate the gap at J = −8 meV.',
  },
  wave: {
    correct: 'edge',
    both: 'The center has ka = 0. Its sine factor is zero for every J.',
    edge: 'Correct. The center stays at zero. At the zone edge, the energy is 4JS, so it doubles.',
    neither: 'The edge has ka = π, so its sine factor is one. Try doubling J at that wavevector.',
  },
  transfer: {
    correct: 'positive',
    negative: 'Negative J puts the singlet below the triplet. Use the observed ordering to choose the sign.',
    positive: 'Correct. The triplet is lower for positive J, and the singlet lies J = 5 meV above it.',
    double: 'Check the difference Eₛ − Eₜ. The two coefficients add to one, so +10 meV gives a 10 meV gap.',
  },
};

for (const [question, choices] of Object.entries(feedbackMessages)) {
  const form = byId(question + '-question');
  const feedback = byId(question + '-feedback');
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const selected = new FormData(form).get('answer');
    feedback.dataset.correct = String(selected === choices.correct);
    feedback.textContent = choices[selected];
  });
  form.addEventListener('change', () => {
    feedback.textContent = '';
    delete feedback.dataset.correct;
  });
}

if (window.location.protocol === 'file:') {
  const launch = document.querySelector('#lab .primary');
  launch.hidden = true;
  document.querySelector('.lab-note').textContent = 'Open the downloaded notebook in Jupyter. The browser lab is available when the course is served over HTTP.';
}
