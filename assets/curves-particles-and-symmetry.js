// A line in the real plane is unchanged by a half-turn. Its point on the
// real circle of the complex projective line therefore uses twice the angle.
(() => {
  const figure = document.querySelector('.curve-programme .point-collision');
  if (!figure) return;
  const controls = figure.querySelector('.collision-controls');
  const separation = controls.querySelector('#separation');
  const direction = controls.querySelector('#direction');
  const apart = controls.querySelector('#separation-value');
  const degrees = controls.querySelector('#direction-value');
  const line = figure.querySelector('.point-pair line');
  const pair = figure.querySelectorAll('.point-pair circle');
  const mark = figure.querySelector('.line-mark');

  function place(dot, x, y) {
    dot.setAttribute('cx', x.toFixed(3));
    dot.setAttribute('cy', y.toFixed(3));
  }

  function update() {
    const r = separation.valueAsNumber / 100;
    const theta = direction.valueAsNumber * Math.PI / 180;
    const x = 165 * Math.cos(theta), y = -60 * Math.sin(theta);
    line.setAttribute('visibility', r ? 'visible' : 'hidden');
    line.setAttribute('x1', -x);
    line.setAttribute('y1', -y);
    line.setAttribute('x2', x);
    line.setAttribute('y2', y);
    place(pair[0], -r*x, -r*y);
    place(pair[1], r*x, r*y);
    place(mark, 75 * Math.cos(2*theta), -56.25 * Math.sin(2*theta));
    apart.value = r ? separation.value + '%' : 'Coincident';
    degrees.value = direction.value + '°';
    separation.setAttribute('aria-valuetext', r ? apart.value : 'The two points coincide');
    direction.setAttribute('aria-valuetext', direction.value + ' degrees');
  }

  controls.addEventListener('input', update);
  update();
  controls.hidden = false;
})();

// A single turn in the base exchanges the two lifts. A second restores them.
(() => {
  const figure = document.querySelector('.curve-programme .double-cover');
  if (!figure) return;
  const button = figure.querySelector('button');
  const caption = figure.querySelector('[role=status]');
  const points = Array.from(figure.querySelectorAll('.edge'), line => line.points);
  const marks = figure.querySelectorAll('.traveller');
  const section = figure.querySelector('.cross-section');
  const steps = points[0].numberOfItems - 1;
  let swapped = 0;
  button.hidden = false;
  button.addEventListener('click', () => {
    if (button.getAttribute('aria-disabled') === 'true') return;
    button.setAttribute('aria-disabled', 'true');
    const duration = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 2350;
    const start = performance.now();
    function move(now) {
      const t = duration ? Math.max(0, Math.min(1, (now - start) / duration)) : 1;
      const pos = steps * (1 - Math.cos(Math.PI * t)) / 2;
      const i = Math.min(Math.floor(pos), steps - 1);
      const coords = [];
      marks.forEach((mark, k) => {
        const rail = points[(k + swapped) % 2];
        const a = rail.getItem(i), b = rail.getItem(i + 1);
        const x = a.x + (pos - i) * (b.x - a.x);
        const y = a.y + (pos - i) * (b.y - a.y);
        coords.push(x + ',' + y);
        mark.setAttribute('transform', 'translate(' + x + ',' + y + ')');
      });
      section.setAttribute('d', 'M' + coords.join('L'));
      if (t < 1) return requestAnimationFrame(move);
      swapped = 1 - swapped;
      caption.textContent = swapped ? 'One turn. The points have traded places.' : 'Two turns. Both points are home again.';
      button.textContent = swapped ? 'Go round again' : 'Follow one turn';
      button.removeAttribute('aria-disabled');
    }
    requestAnimationFrame(move);
  });
})();

// The same monomial x^(-2)y has counting exponent chi on X and chi+2 on X'.
(() => {
  const figure = document.querySelector('.curve-programme #exchange');
  if (!figure) return;
  const button = figure.querySelector('button');
  const [chi, weight] = figure.querySelectorAll('.sketch-values b');
  button.addEventListener('click', () => {
    const exchanged = figure.classList.toggle('exchanged');
    chi.textContent = exchanged ? '−1' : '−2';
    weight.textContent = exchanged ? '−2' : '+1';
    button.textContent = exchanged ? 'Exchange back' : 'Exchange circles';
  });
  figure.querySelector('.sketch-controls').hidden = false;
})();

// Without scripting the diagram shows the result of the third multiplication.
(() => {
  const figure = document.querySelector('.curve-programme #steps');
  if (!figure) return;
  const [next, restart] = figure.querySelectorAll('button');
  const [original, graded] = figure.querySelectorAll('.sketch-values b');
  const marks = figure.querySelectorAll('.chain-position');
  let step = 0;
  function show(n) {
    step = n;
    figure.classList.toggle('complete', n === 3);
    for (const mark of marks) mark.setAttribute('x', 38 + 56*n);
    const label = n ? 'Step ' + n : 'Start';
    original.textContent = n === 3 ? '½ of top class' : label;
    graded.textContent = n === 3 ? 'Zero' : label;
    next.textContent = ['Take one step', 'Take step two', 'Take step three', 'Third step'][n];
    next.setAttribute('aria-disabled', String(n === 3));
    restart.disabled = n === 0;
  }
  next.addEventListener('click', () => { if (step < 3) show(step + 1); });
  restart.addEventListener('click', () => { show(0); next.focus(); });
  show(0);
  figure.querySelector('.sketch-controls').hidden = false;
})();

// The limiting amplitude is 2 exp(-2r) on one ray. At stretch L the density
// is 4 exp(-4x/L)/L. Draw radii proportional to its square root.
(() => {
  const figure = document.querySelector('.curve-programme #horn');
  if (!figure) return;
  const slider = figure.querySelector('input');
  const fraction = figure.querySelector('.sketch-values div:last-child b');
  const stretch = figure.querySelector('output');
  const sections = Array.from(figure.querySelectorAll('.horn-sections'), group => ({
    rings: Array.from(group.querySelectorAll('ellipse')),
    mesh: group.querySelector('path')
  }));
  const mouth = figure.querySelector('.mouth');
  const ring = figure.querySelector('.gold-ring');
  const leader = figure.querySelector('.leader');

  function draw() {
    const L = slider.valueAsNumber;
    const radius = x => 107 / Math.sqrt(L) * Math.exp(-2*x/L);
    function resize(ellipse) {
      const x = ellipse.cx.baseVal.value;
      const r = radius(x/48);
      ellipse.setAttribute('rx', .39*r);
      ellipse.setAttribute('ry', r);
      return {x, r};
    }
    for (const {rings, mesh} of sections) {
      const crossSections = rings.map(resize);
      // Connect points at the same angle along the near side of the horn.
      let path = '';
      for (let i = 0; i <= 16; i++) {
        const angle = Math.PI * (i/16 - .5);
        const dx = .39*Math.cos(angle), dy = Math.sin(angle);
        path += 'M' + crossSections.map(({x,r}) =>
          (x + dx*r).toFixed(2) + ',' + (dy*r).toFixed(2)).join(' ');
      }
      mesh.setAttribute('d', path);
    }
    mouth.setAttribute('transform', 'scale(' + .39*radius(0) + ' ' + radius(0) + ')');
    resize(ring);
    leader.setAttribute('d', 'M48 ' + (-radius(1)) + 'L44 -61L64 -73');
    const percentage = (-100*Math.expm1(-4/L)).toFixed(1) + '%';
    fraction.textContent = percentage;
    stretch.value = L.toFixed(1) + '×';
    slider.setAttribute('aria-valuetext', L.toFixed(1) + ' times, ' + percentage + ' before the ring');
  }
  slider.addEventListener('input', draw);
  draw();
  figure.querySelector('.sketch-controls').hidden = false;
})();
