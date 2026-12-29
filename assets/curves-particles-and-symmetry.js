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

// The paired half-lines in §2 of What belongs to a curve? β is heat
// time, not real time. Integrate to the detector edge analytically,
// independently of the mesh. The two infinite endpoints are ordered.
(() => {
  const root = document.querySelector('.curve-programme #experiment');
  if (!root) return;
  const find = selector => root.querySelector(selector);
  const time = find('#heat-time'), reach = find('#heat-reach');
  const clock = find('#heat-time-value'), radius = find('#heat-reach-value');
  const play = find('#heat-play'), reset = find('#heat-reset');
  const result = find('.heat-verdict');
  const presets = root.querySelectorAll('[data-first]');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const plots = Array.from(root.querySelectorAll('.heat-plot'), figure => ({
    bound: figure.dataset.model === 'bound',
    svg: figure.querySelector('svg'),
    slices: [...figure.querySelectorAll('.heat-slice'), figure.querySelector('.heat-profile')],
    gate: figure.querySelector('.heat-gate'),
    note: figure.querySelector('.heat-note'),
    bead: figure.querySelector('.heat-bead'),
    window: figure.querySelector('.heat-window'),
    number: figure.querySelector('.heat-reading b'),
    meter: figure.querySelector('.heat-meter span'),
    desc: figure.querySelector('desc')
  }));

  // erfc(x) = Q(1/2, x²). Use a series for small x and a continued
  // fraction for the tail, where subtracting erf from 1 loses accuracy.
  function erfc(x) {
    if (x < 0) return 2 - erfc(-x);
    if (x > 27) return 0;
    const z = x*x, factor = x * Math.exp(-z) / Math.sqrt(Math.PI);
    if (z < 1.5) {
      let term = 2, sum = term;
      for (let i = 1; i <= 30 && term > 1e-16; ++i) {
        term *= z / (i + 0.5);
        sum += term;
      }
      return 1 - factor*sum;
    }
    let b = z + 0.5, c = 1e100, d = 1/b, h = d;
    for (let i = 1; i <= 80; ++i) {
      const a = -i * (i - 0.5);
      b += 2;
      c = b + a/c;
      d = 1 / (b + a*d);
      const step = c*d;
      h *= step;
      if (Math.abs(step - 1) < 2e-15) break;
    }
    return factor*h;
  }

  // For m = ±1 this is exp(-β/4) F_m(2r). The m=0 pair is Gaussian.
  const tail = (r, s, m) => 0.5*Math.exp(-2*m*r)*erfc(2*r/s - m*s/2);
  function density(r, beta, bound) {
    if (beta === Infinity) return bound ? 2*Math.exp(-2*r) : 0;
    const s = Math.sqrt(beta);
    const free = 4*Math.exp(-4*r*r/beta) / (s*Math.sqrt(Math.PI));
    return bound ? free*Math.exp(-beta/4) + 2*(tail(r,s,1) - tail(r,s,-1)) : free;
  }
  function inside(R, beta, bound, first) {
    if (R === Infinity) return beta === Infinity && first === 'time' && !bound ? 0 : 1;
    if (beta === Infinity) return bound ? -Math.expm1(-2*R) : 0;
    if (!R) return 0;
    const s = Math.sqrt(beta);
    return bound ? 1 - tail(R,s,1) - tail(R,s,-1) : 1 - erfc(2*R/s);
  }

  function drawSurface(plot, beta) {
    const last = plot.slices.length - 1;
    plot.slices.forEach((path, i) => {
      // The last finite tick is 2^12. At infinity only the front
      // profile is replaced by the pointwise limit.
      const b = i === last ? beta : Math.min(beta,4096)**(i/last);
      let line = 'M';
      for (let j=0; j<=80; ++j) {
        line += (4.5*j) + ',' + (-44*density(j/20,b,plot.bound)).toFixed(2) + ' ';
      }
      path.setAttribute('d', line + 'V0H0Z');
    });
  }

  let first = '', previousTime, frame, started, initial;
  function render(order) {
    const beta = time.value === time.max ? Infinity : 2**(time.valueAsNumber/10);
    const R = reach.value === reach.max ? Infinity : reach.valueAsNumber/20;
    const late = beta === Infinity, wide = R === Infinity;
    if (late && wide) first = order || first || 'time';
    else first = late ? 'time' : wide ? 'range' : '';
    const t = late ? '∞' : beta.toLocaleString('en-US', {maximumFractionDigits:2});
    const r = wide ? '∞' : R.toFixed(2);
    clock.value = t;
    radius.value = r;
    const reading = [];
    for (const plot of plots) {
      if (beta !== previousTime) drawSurface(plot, beta);
      const percentage = 100*inside(R,beta,plot.bound,first);
      // A finite window never contains the entire signal, even if
      // the tail falls below machine precision.
      const percent = !wide && percentage > 99.95 ? '>99.9%' : percentage.toFixed(1) + '%';
      const note = beta < 256 ? '' : plot.bound ? 'Stays near the origin'
        : late && first === 'time' ? 'Gone at every fixed range' : 'Spreads beyond view →';
      if (plot.note.textContent !== note) plot.note.textContent = note;
      plot.window.setAttribute('width', wide ? 360 : R*90);
      plot.gate.setAttribute('visibility', wide ? 'hidden' : 'visible');
      if (!wide) {
        plot.gate.setAttribute('transform','translate(' + R*90 + ' 0)');
        plot.bead.setAttribute('cy',-44*density(R,beta,plot.bound));
      }
      plot.number.textContent = percent;
      plot.meter.style.width = percentage + '%';
      plot.desc.textContent = 'Time ' + t + ', range ' + r + '. Detector reading ' + percent +
        (late && wide ? ', taking ' + first + ' first.' : '.');
      reading.push(percent);
    }
    previousTime = beta;
    const spoken = ', bound system ' + reading[0] + ', continuum alone ' + reading[1];
    time.setAttribute('aria-valuetext', (late ? 'Infinite time' : t) + spoken);
    reach.setAttribute('aria-valuetext', (wide ? 'All distances' : r) + spoken);
    for (const button of presets) {
      button.setAttribute('aria-pressed', String(late && wide && button.dataset.first === first));
    }
    let text;
    if (late && wide) {
      text = first === 'time'
        ? 'One and zero. Wait at fixed range first. By the time you widen the detector, the continuum signal has vanished from every finite interval.'
        : 'One and one. Include all distances first. The detector follows the spreading signal however far it goes. Both totals stay one.';
    } else if (wide) {
      text = 'Both readings are one. You have included even the part beyond the drawing. Now let time tend to infinity.';
    } else if (!R) {
      text = 'At zero range the detector sees nothing. Move the gold marker to the right to include some of the signal.';
    } else if (late) {
      text = 'The bound state leaves a signal inside the marker. The continuum leaves none. Now extend the range to infinity.';
    } else if (beta >= 256) {
      text = 'The bound profile has settled. The continuum spreads farther as you wait. Widen the detector to recover more of it.';
    } else if (R >= 2.5 || beta <= 2) {
      text = 'Hold the range fixed and let time pass. Watch how much of each signal stays to the left of the marker.';
    } else {
      text = 'Keep the gold marker fixed and let time pass. One signal stays near the origin. The other spreads out beyond the detector.';
    }
    if (result.textContent !== text) result.textContent = text;
    play.lastElementChild.textContent = reduced.matches ? (late ? 'Start again' : 'Late time')
      : frame ? 'Pause' : late ? 'Replay' : 'Let time pass';
    play.classList.toggle('playing', Boolean(frame));
  }

  function stop() {
    if (frame) cancelAnimationFrame(frame);
    frame = null;
  }
  function tick(now) {
    const next = Math.min(+time.max, initial + Math.floor((now-started)/75));
    if (next === +time.max) stop();
    else frame = requestAnimationFrame(tick);
    if (next !== time.valueAsNumber) {
      time.value = next;
      render();
    }
  }
  play.addEventListener('click', () => {
    if (frame) stop();
    else if (reduced.matches) time.value = time.value === time.max ? 0 : time.max;
    else {
      if (time.value === time.max) time.value = 0;
      initial = time.valueAsNumber;
      started = performance.now();
      frame = requestAnimationFrame(tick);
    }
    render();
  });
  reset.addEventListener('click', () => {
    stop();
    time.value = time.defaultValue;
    reach.value = reach.defaultValue;
    render();
  });
  for (const button of presets) button.addEventListener('click', () => {
    stop();
    time.value = time.max;
    reach.value = reach.max;
    render(button.dataset.first);
  });
  reduced.addEventListener('change', () => { stop(); render(); });
  time.addEventListener('input', () => { stop(); render(); });
  reach.addEventListener('input', () => render());
  for (const {svg} of plots) {
    function move(event) {
      const point = new DOMPoint(event.clientX,event.clientY).matrixTransform(svg.getScreenCTM().inverse());
      reach.value = Math.min(80, Math.round((point.x-19)/4.5));
      render();
    }
    // A vertical swipe through either plot should only scroll the page.
    let touchStart;
    svg.addEventListener('pointerdown', event => {
      if (!event.isPrimary || event.button !== 0) return;
      svg.setPointerCapture(event.pointerId);
      touchStart = event.pointerType === 'touch' ? event : null;
      if (!touchStart) move(event);
    });
    svg.addEventListener('pointermove', event => {
      if (!event.isPrimary || !svg.hasPointerCapture(event.pointerId)) return;
      if (touchStart) {
        const dx = Math.abs(event.clientX-touchStart.clientX);
        if (dx < 6 || dx < Math.abs(event.clientY-touchStart.clientY)) return;
        touchStart = null;
      }
      move(event);
    });
    svg.addEventListener('pointerup', event => {
      if (event.pointerId === touchStart?.pointerId) move(event);
      touchStart = null;
    });
    svg.addEventListener('pointercancel', () => { touchStart = null; });
  }
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && frame) { stop(); render(); }
  });
  render();
  find('.heat-tools').hidden = false;
  find('.heat-result').hidden = false;
})();
