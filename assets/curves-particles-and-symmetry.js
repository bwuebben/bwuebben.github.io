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
