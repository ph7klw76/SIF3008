(() => {
  const byId = (id) => document.getElementById(id);
  const teal = '#076d73';
  const gold = '#926021';
  const quiet = '#52697d';
  const grid = '#cddbe2';
  const labels = '#24384d';
  const motion = byId('motion-mode');
  const landscape = byId('landscape-mode');
  let selected = 'motion';
  let task;

  function start(canvas) {
    const {width, height} = canvas.getBoundingClientRect();
    const scale = Math.min(window.devicePixelRatio || 1, 3);
    canvas.width = Math.round(width * scale);
    canvas.height = Math.round(height * scale);
    const context = canvas.getContext('2d');
    context.setTransform(scale, 0, 0, scale, 0, 0);
    context.font = '13px "Segoe UI", sans-serif';
    context.lineJoin = 'round';
    return {context, width, height};
  }

  function line(context, points, color, width = 1, dash = []) {
    context.beginPath();
    points.forEach(([x, y], index) => index === 0 ? context.moveTo(x, y) : context.lineTo(x, y));
    context.strokeStyle = color;
    context.lineWidth = width;
    context.setLineDash(dash);
    context.stroke();
    context.setLineDash([]);
  }

  function dot(context, [x, y], color, open = false, radius = 4) {
    context.beginPath();
    context.arc(x, y, radius, 0, 2 * Math.PI);
    context.fillStyle = open ? '#fff' : color;
    context.strokeStyle = color;
    context.lineWidth = 1.7;
    context.fill();
    context.stroke();
  }

  function text(context, value, x, y, align = 'left') {
    context.textAlign = align;
    context.fillStyle = labels;
    context.fillText(value, x, y);
  }

  function chart(canvas, {xTicks, yTicks, xLabel, yLabel, xFormat = String}) {
    const {context, width, height} = start(canvas);
    const left = 40;
    const right = width - 19;
    const top = 36;
    const bottom = height - 47;
    const x = (value) => left + (right - left) * (value - xTicks[0]) / (xTicks.at(-1) - xTicks[0]);
    const y = (value) => bottom - (bottom - top) * (value - yTicks[0]) / (yTicks.at(-1) - yTicks[0]);
    for (const tick of xTicks) {
      line(context, [[x(tick), top], [x(tick), bottom]], grid);
      text(context, xFormat(tick), x(tick), bottom + 18, 'center');
    }
    for (const tick of yTicks) {
      line(context, [[left, y(tick)], [right, y(tick)]], grid);
      text(context, String(tick).replace('-', '−'), left - 5, y(tick) + 4, 'right');
    }
    line(context, [[left, top], [left, bottom], [right, bottom]], quiet);
    text(context, yLabel, left, 21);
    text(context, xLabel, (left + right) / 2, height - 9, 'center');
    return {context, point: (a, b) => [x(a), y(b)]};
  }

  function drawOrbit(states) {
    const {context, width, height} = start(byId('orbit-chart'));
    const radius = Math.min(width, height) * 0.33;
    const x0 = width / 2;
    const y0 = height * 0.55;
    const cosine = Math.cos(0.43);
    const sine = Math.sin(0.43);
    const elevation = 0.31;
    const project = ([x, y, z]) => [
      x0 + radius * (cosine * x - sine * y),
      y0 - radius * (elevation * (sine * x + cosine * y) + Math.sqrt(1 - elevation ** 2) * z),
    ];
    context.beginPath();
    context.arc(x0, y0, radius, 0, 2 * Math.PI);
    context.strokeStyle = grid;
    context.stroke();
    for (const z of [-0.5, 0, 0.5]) {
      const part = Math.sqrt(1 - z * z);
      const ring = Array.from({length: 65}, (_, i) => {
        const a = Math.PI * i / 32;
        return project([part * Math.cos(a), part * Math.sin(a), z]);
      });
      line(context, ring, grid);
    }
    const pole = project([0, 0, 1.1]);
    line(context, [[x0, y0], pole], gold, 1.4);
    line(context, [[pole[0] - 4, pole[1] + 7], pole, [pole[0] + 4, pole[1] + 7]], gold, 1.4);
    text(context, '+z field', pole[0] + 8, pole[1] + 4);
    const orbit = states.map(({m}) => project(m));
    line(context, orbit, teal, 2.2);
    line(context, [[x0, y0], orbit.at(-1)], teal, 1.5);
    dot(context, orbit[0], teal, true);
    dot(context, orbit.at(-1), teal);
  }

  function drawMotion() {
    const damping = Number(byId('damping').value);
    const theta = Number(byId('tilt').value);
    const states = Array.from({length: 181}, (_, i) => {
      const tau = i * MagneticModel.timeEnd / 180;
      return {tau, ...MagneticModel.axial(tau, damping, theta)};
    });
    const last = states.at(-1);
    const endAngle = Math.acos(last.m[2]) / MagneticModel.radians;
    const deltaEnergy = last.energy - states[0].energy;
    byId('damping-value').value = damping.toFixed(2);
    byId('tilt-value').value = `${theta}°`;
    byId('motion-result').textContent = `At τ = 12, the tilt is ${endAngle.toFixed(1)}° and Δe = ${deltaEnergy.toFixed(3).replace('-', '−')}.`;
    byId('orbit-chart').setAttribute('aria-label', `Magnetization path from a ${theta}° tilt to ${endAngle.toFixed(1)}°`);
    const {context, point} = chart(byId('energy-chart'), {
      xTicks: [0, 3, 6, 9, 12], yTicks: [-1, -0.5, 0, 0.5, 1], xLabel: 'Dimensionless time τ', yLabel: 'Normalized energy e',
    });
    line(context, states.map(({tau, energy}) => point(tau, energy)), teal, 2.3);
    line(context, [point(0, states[0].energy), point(12, states[0].energy)], gold, 1.8, [6, 4]);
    drawOrbit(states);
  }

  function drawLandscape() {
    const ratio = Number(byId('ratio').value);
    const reverse = MagneticModel.reverse(ratio);
    const state = ratio < 1 ? (ratio === 0 ? 'a minimum degenerate with 0°' : 'a metastable minimum')
      : ratio === 1 ? 'flat to quadratic order and unstable at quartic order' : 'unstable under a small tilt';
    byId('ratio-value').value = ratio.toFixed(2);
    byId('landscape-result').textContent = `At 180° the direction is ${state}.` + (reverse.barrierAngle === null ? '' :
      ` To leave this minimum, the barrier is Δe = ${reverse.barrierEnergy.toFixed(3)} at ${reverse.barrierAngle.toFixed(1)}°.`);
    byId('landscape-chart').setAttribute('aria-label', `Uniaxial energy curve. The reverse direction is ${state}.`);
    const {context, point} = chart(byId('landscape-chart'), {
      xTicks: [0, 45, 90, 135, 180], yTicks: [-1.5, -1, -0.5, 0, 0.5, 1, 1.5],
      xLabel: 'Angle to the field θ', yLabel: 'Normalized energy e', xFormat: (theta) => `${theta}°`,
    });
    const energyPoint = (degrees) => point(degrees, MagneticModel.landscape(degrees, ratio));
    line(context, Array.from({length: 181}, (_, i) => energyPoint(i)), teal, 2.4);
    dot(context, energyPoint(180), teal);
    if (reverse.barrierAngle !== null) dot(context, energyPoint(reverse.barrierAngle), gold, true);
  }

  function queueDraw() {
    cancelAnimationFrame(task);
    task = requestAnimationFrame(() => selected === 'motion' ? drawMotion() : drawLandscape());
  }

  for (const mode of [motion, landscape]) mode.addEventListener('click', () => {
    selected = mode === motion ? 'motion' : 'landscape';
    for (const button of [motion, landscape]) {
      const active = button === mode;
      button.setAttribute('aria-pressed', String(active));
      byId(button.getAttribute('aria-controls')).hidden = !active;
    }
    queueDraw();
  });
  for (const id of ['damping', 'tilt', 'ratio']) byId(id).addEventListener('input', queueDraw);
  new ResizeObserver(queueDraw).observe(byId('explore'));
  queueDraw();
})();
