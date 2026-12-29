// The topic guides use ordinary disclosures so their text and links survive
// without scripting. Also reveal nested targets in browsers that do not open
// enclosing disclosures on fragment navigation.
(() => {
  'use strict';
  function reveal() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target) return;
    let changed = false;
    for (let node = target; node; node = node.parentElement) {
      if (node.tagName === 'DETAILS' && !node.open) {
        node.open = true;
        changed = true;
      }
    }
    if (changed) target.scrollIntoView();
  }
  reveal();
  window.addEventListener('hashchange', reveal);

  const plate = document.querySelector('.ucc-plate');
  const panel = plate.querySelector('.ucc-covers');
  const degrees = panel.querySelector('.ucc-degrees');
  const angle = panel.querySelector('#ucc-angle');
  const points = panel.querySelectorAll('.ucc-fibre circle');
  const ring = panel.querySelector('.ucc-lift');
  const marked = panel.querySelector('.ucc-image');
  const answer = panel.querySelector('.ucc-answer');
  const note = panel.querySelector('.ucc-return');
  const turn = panel.querySelector('.ucc-turn');
  const readout = panel.querySelector('.ucc-readout');
  const power = panel.querySelector('.ucc-power');
  let frame = 0;
  const fractions = ['1', '⅛', '1⁄27', '1⁄64'];
  function place(el, x, theta) {
    el.setAttribute('cx', x + 103*Math.cos(theta));
    el.setAttribute('cy', 146 - 53*Math.sin(theta));
  }
  function draw() {
    const d = Number(degrees.querySelector(':checked').value);
    const turns = angle.valueAsNumber / 360;
    const theta = turns * 2 * Math.PI;
    place(marked, 403, theta);
    points.forEach((dot, k) => {
      dot.setAttribute('r', k < d ? 7 : 0);
      place(dot, 117, (theta + 2*Math.PI*k)/d);
    });
    place(ring, 117, theta/d);
    const label = angle.value + '°';
    readout.textContent = label;
    angle.setAttribute('aria-valuetext', label + ' on the image curve');
    const action = turns === d ? 'Start again' : 'Next full turn ↺';
    if (turn.textContent !== action) turn.textContent = action;
    const value = '1 / ' + d + '³ = ' + fractions[d-1];
    let explanation = 'Follow the ring on the left. After one full turn on the right, will the ring be back where it started?';
    if (d === 1) explanation = 'The map is one-to-one. Both points return together.';
    else if (turns === d) explanation = 'The ring is home. One turn on the covering sphere took ' + d + ' turns on the image curve.';
    else if (turns && Number.isInteger(turns)) explanation =
      'The image point is back. The ring has advanced ' + (turns === 1 ? 'one place.' : turns + ' places.') + ' Keep going until it returns.';
    if (answer.textContent !== value) answer.textContent = value;
    if (note.textContent !== explanation) note.textContent = explanation;
  }
  function configure() {
    cancelAnimationFrame(frame);
    const d = degrees.querySelector(':checked').value;
    angle.max = 360 * Number(d);
    power.textContent = d;
    draw();
  }
  degrees.addEventListener('change', () => { angle.value = 0; configure(); });
  angle.addEventListener('input', () => { cancelAnimationFrame(frame); draw(); });
  // Each press stops on a whole turn so the permutation is visible.
  turn.addEventListener('click', () => {
    cancelAnimationFrame(frame);
    const start = angle.valueAsNumber;
    const end = start === Number(angle.max) ? 0 : 360 * (1 + Math.floor(start/360));
    if (!end || matchMedia('(prefers-reduced-motion: reduce)').matches) {
      angle.value = end;
      draw();
      return;
    }
    const t0 = performance.now();
    function advance(now) {
      const t = Math.min(1, Math.max(0, (now-t0)/1450));
      angle.value = Math.round(start + (end-start)*(1-Math.cos(Math.PI*t))/2);
      draw();
      if (t < 1) frame = requestAnimationFrame(advance);
    }
    frame = requestAnimationFrame(advance);
  });
  window.addEventListener('pageshow', configure);
  configure();
  degrees.hidden = panel.querySelector('.ucc-sweep').hidden = false;
  for (const button of plate.querySelectorAll('[data-study]')) {
    button.hidden = false;
    button.addEventListener('click', () => {
      const input = document.getElementById(button.dataset.study);
      input.checked = true;
      input.focus({preventScroll:true});
      plate.scrollIntoView({block:'start'});
    });
  }
})();
