'use strict';
const assert = require('node:assert/strict');
const M = require('../numerical-count/model.js');

for (let step = -20; step <= 20; step++) {
  const f = M.fibre(step);
  assert.equal(f.h0 - f.h1, 0);
  assert.equal(f.rank, 0);
  assert.equal(f.h0, step === 0 ? 1 : 0);
  assert.equal(f.determinant, Math.abs(step)/100);
}
// Denominators for the tripled zero section, indexed by genus 2 through 17.
// In particular v3(9) cancels both possible powers at genus ten.
const denominators = [1,3,1,9,1,27,3,81,1,243,27,729,81,2187,81,6561];
for (const [offset, expected] of denominators.entries()) {
  const g = offset+2;
  const triple = M.triple(g, true);
  assert.equal(triple.denominator, expected);
  assert.equal(triple.bound % expected, 0);
  assert.equal(3**triple.power, expected);
  assert.equal(M.triple(g, false).denominator, 1);
  assert.deepEqual(triple.weights,[1,1]);
  assert.deepEqual(M.triple(g, false).weights,[1,-1]);
}
assert.deepEqual(M.compactShift(-14), {integer:22026, remainder:2});
assert.deepEqual(M.compactShift(-15), {integer:23600, remainder:0});
assert.deepEqual(M.compactShift(-13), {integer:20453, remainder:1});
// Compare point sets in the complex plane directly, independently of
// the divisibility test used by the interface.
let tests=0;
for (const name of ['double','cyclic','crossing']) {
  for (let i=0; i<=100; i++) {
    const x=i/100;
    const start=M.sheets(name,x,0).points;
    for (const p of start) {
      const a=p.x, b=p.y;
      const square=[a*a-b*b,2*a*b], cube=[a**3-3*a*b*b,3*a*a*b-b**3];
      const error=name==='double' ? [square[0]-x,square[1]] :
        name==='cyclic' ? [cube[0]-x,cube[1]] : [cube[0]-a*x,cube[1]-b*x];
      assert.ok(Math.hypot(...error)<1e-10);
    }
    for(let degrees=0; degrees<=360; degrees++) {
      const {points,preserved} = M.sheets(name,x,degrees);
      assert.equal(points.length,name==='double'?2:3);
      const indices=points.map(p=>start.findIndex(q=>Math.hypot(p.x-q.x,p.y-q.y)<1e-10));
      assert.equal(preserved,indices.every(j=>j>=0));
      if(x) assert.deepEqual(points.map(p=>p.target),indices.map(j=>j<0?null:j));
      else assert.ok(points.every(p=>p.target===null));
      tests++;
    }
  }
}
assert.equal(M.sheets('cyclic',1,180).preserved,false);
assert.deepEqual(M.sheets('crossing',1,180).points.map(p=>p.target),[1,0,2]);
assert.deepEqual(M.sheets('cyclic',1,120).points.map(p=>p.target),[1,2,0]);
// Genus-four net, length one, quadratic coefficient. Published comparison
// values for the full and truncated calculations at both specializations.
assert.deepEqual(M.jet(1,3),{full:'249/64',omitted:'-87/64',correction:'21/4'});
assert.deepEqual(M.jet(2,5),{full:'2913/686',omitted:'-1203/686',correction:'6'});
console.log('Passed 41 line bundles, 32 local denominators, 3 compact shifts, '+tests+' fibre rotations and both jet comparisons.');
