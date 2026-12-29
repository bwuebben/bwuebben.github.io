// Bell pairs (1,4), (2,5), (3,6). Each split pair contributes one bit.
(() => {
  const figure = document.querySelector('.emission');
  const slider = figure.querySelector('input');
  const bonds = figure.querySelectorAll('.bonds path');
  const dots = figure.querySelectorAll('.qubits circle');
  const labels = figure.querySelectorAll('.qubit-labels text');
  function measure() {
    const n = slider.valueAsNumber;
    let bits = 0;
    bonds.forEach((arc, i) => {
      const split = i < n && n <= i + 3;
      arc.classList.toggle('complete', !split);
      if (split) bits++;
    });
    dots.forEach((dot, i) => {
      dot.classList.toggle('released', i < n);
      labels[i].classList.toggle('released', i < n);
    });
    figure.querySelector('.cut').setAttribute('transform', `translate(${30 + 50 * n} 0)`);
    const result = `${bits} ${bits === 1 ? 'bit' : 'bits'}`;
    figure.querySelector('output').value = `${n} of 6 · ${result}`;
    slider.setAttribute('aria-valuetext', `${n} of 6 qubits released, entropy ${result}`);
    figure.querySelector('desc').textContent =
      `After ${n} emissions, ${bits} of the three pairs cross the boundary. Each contributes one bit.`;
  }
  slider.addEventListener('input', measure);
  measure();
  figure.querySelector('.emission-control').hidden = false;
})();

// Let a long reading list scroll up until its last paper clears the return bar.
if ('ResizeObserver' in window) {
  const measureLists = new ResizeObserver(entries => {
    for (const {target, contentRect} of entries) {
      target.style.setProperty('--reading-height', contentRect.height + 'px');
    }
  });
  document.querySelectorAll('.physics-topic aside').forEach(list => measureLists.observe(list));
}
