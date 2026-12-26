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
