/* Algebra and coordinates for What a numerical count forgets. */
(function (root, make) {
  const model = make();
  if (typeof module === 'object' && module.exports) module.exports = model;
  else root.CountModel = model;
})(globalThis, () => {
  'use strict';
  // C/(Z+iZ), along a short real segment in a centred coordinate at O.
  // The signed coordinate is measured in hundredths of a real period.
  function fibre(step) {
    const h = Number(step === 0);
    return {z: step / 100, h0: h, h1: h, rank: h - h, determinant: Math.abs(step / 100)};
  }

  function valuation3(n) {
    let order = 0;
    while (n > 0 && n % 3 === 0) { order++; n /= 3; }
    return order;
  }
  // Local triple class only. The minimum product of evaluation weights
  // is a separate bound, not in general the denominator.
  function triple(g, scalar) {
    if (!Number.isInteger(g) || g < 2 || g > 17) throw RangeError('Use genus 2 through 17');
    const k = Math.floor((g - 1) / 2);
    const power = !scalar ? 0 : g % 2 ? k : Math.max(0, k - 2 - valuation3(2*k + 1));
    return {power, denominator: 3**power, bound: 3**k, weights: [1, scalar ? 1 : -1]};
  }

  function compactShift(primitive) {
    const numerator = -4720 * primitive;
    return {integer: Math.floor(numerator / 3), remainder: numerator % 3};
  }

  // The complex fibre over a positive real x in y^n = x, optionally
  // together with y=0. Retain all labels when the roots coalesce.
  const covers = {
    double: {degree: 2, cycle: 2, equation: 'y² = x'},
    cyclic: {degree: 3, cycle: 3, equation: 'y³ = x'},
    crossing: {degree: 3, cycle: 2, equation: 'y(y² − x) = 0'}
  };
  function sheets(name, x, degrees) {
    const {degree, cycle, equation} = covers[name];
    const radius = x ** (1 / cycle);
    const aligned = (degrees * cycle) % 360 === 0;
    const points = Array.from({length: degree}, (_, i) => {
      const angle = (i / cycle + degrees / 360) * 2 * Math.PI;
      const fixed = i === cycle;
      return {
        x: fixed ? 0 : radius * Math.cos(angle), y: fixed ? 0 : radius * Math.sin(angle),
        target: x === 0 ? null : fixed ? i : aligned ? (i + degrees * cycle / 360) % cycle : null
      };
    });
    return {degree, cycle, equation, points, preserved: x === 0 || aligned};
  }

  // Genus four, length one: the x² coefficient of the jet formula.
  // Integer arithmetic throughout the two displayed specializations.
  function rational(n, d) {
    let a = Math.abs(n), b = d;
    while (b) [a, b] = [b, a % b];
    return d === a ? String(n / a) : (n / a) + '/' + (d / a);
  }
  function jet(p, q) {
    const n = 3*p*(59*p*p - 14*p*q + 35*q*q), d = 4*(p+q)**3;
    const term = 21*p * 4*(p+q)**2; // 36 V₃ = 21κ/(1+κ)
    return {full: rational(n, d), omitted: rational(n - term, d), correction: rational(term, d)};
  }
  return {fibre, triple, compactShift, covers, sheets, jet};
});
