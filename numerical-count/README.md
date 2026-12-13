# What a numerical count forgets

Open [the explorer](./) through the site preview server. The calculations run
locally. The page uses no external libraries. The models are in `model.js`,
the diagrams and interactions in `app.js`. Edit the page body in `index.html`
and refresh the shared navigation and asset versions with the site build.

## Sources and interpretation

1. [Circle exchange for stable pairs on balanced local curves](../papers/all-orders-circle-exchange/),
   “The theta class in degree one”. On the elliptic example the local
   differential can be written as multiplication by a parameter z. The
   graph uses its absolute value in this trivialization. The torus uses a
   schematic embedding of the Picard variety. Its shape carries no metric
   information about the line bundles. The determinant section is a section
   of the dual of the determinant of cohomology.
2. [Triple curves and unbounded denominators](../papers/triple-curves-unbounded-denominators/),
   first theorem, and [Integral generators](../papers/integral-generators-threefold-curves/).
   The two orbit diagrams illustrate the actions. The exact denominator is
   evaluated separately by the genus formula. For the compact test, see
   [A counterexample to integral product exponents](../papers/universal-integrality-counterexample/),
   final proof, and the [geometric product formula](../papers/geometric-universal-curve-product/).
   Only −14 is the primitive count of the given threefold. The other choices
   test the congruence. The higher elementary coefficient is left unknown.
3. [Spectral covers and poles](../papers/spectral-cover-poles/), “Leading
   coefficients in arbitrary degree”. Rotating the marked points tests
   equality of sets in one complex fibre. At zero the roots coincide and
   there is no permutation of distinct points. The accompanying real slice
   keeps the different local equations visible.
4. [A crossing formula for the refined index of spectral cubics](../papers/spectral-cubic-crossing-formula/),
   section 1, genus-four net. The example extracts the coefficient of the
   square of 1 − t⁻² at length one. The second-jet term is 36 times
   7κ/(12(1+κ)). The two full and two truncated values are tabulated in the
   paper and in the published
   [reference values](https://github.com/bwuebben/universal-curve-counting/blob/7cd5b00b/spectral_curve_crossing_formula/reference-values.json).
   The real-slice coordinate and the expansion variable are independent.

## Checks

Run `node tools/check-numerical-count.cjs` from the website root. It checks the
displayed arithmetic, the local equations, and every angle and base value in
the cover controls against direct comparison of the complex points. The tests
verify implementation of the formulas. They do not reproduce the proofs.
