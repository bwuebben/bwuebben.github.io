// Run against a locally served build or the deployed site.
const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const root = new URL(process.argv[2] || 'http://127.0.0.1:8000');
const guide = new URL('/research/geometry/from-curve-counts-to-harmonic-forms/', root);
const sections = ['seven-copies','circle-exchange','clusters','higgs-fields','periods'];
const universal = '/research/calabi-yau/universal-curve-counting/';
const physics = '/research/curves-particles-and-symmetry/';

async function exercise(page) {
  const rows = () => page.locator('.calculation tbody tr').evaluateAll(elements =>
    elements.map(row => [...row.cells].slice(1).map(cell => cell.innerText)));
  const check = selector => page.locator(selector + ' input').press('Space');
  const coefficient = ['½','−1','3⁄2'];
  assert.deepEqual(await rows(), [coefficient, ['3','−6','9']]);
  await check('#seven-copies');
  assert.deepEqual(await rows(), [coefficient, coefficient]);
  await check('#seven-copies');

  // Measure the rendered points relative to the SVG origin in user units.
  const coordinates = selector => page.locator(selector).evaluateAll(circles => circles.map(el => {
    const point = new DOMPoint(el.cx.baseVal.value,el.cy.baseVal.value)
      .matrixTransform(el.getScreenCTM()).matrixTransform(el.ownerSVGElement.getScreenCTM().inverse());
    // Roundoff in the inverse transform can yield -0 for a point on an axis.
    return [Math.round(point.x) + 0, Math.round(point.y) + 0];
  }));
  const triangle = '.moving-grid circle';
  assert.deepEqual(await coordinates(triangle), [[-64,32],[0,-64],[64,32]]);
  await check('.shear');
  assert.deepEqual(await coordinates(triangle), [[-80,32],[32,-64],[48,32]]);
  await check('.shear');
  const clusters = '.pair circle[r="5"],.single';
  assert.deepEqual(await coordinates(clusters), [[-15,-13],[-15,13],[30,0]]);
  await check('.clusters');
  assert.deepEqual(await coordinates(clusters), [[-61,-13],[-61,13],[122,0]]);
  await check('.clusters');

  const count = await page.locator('.periods svg').evaluate(svg => {
    function dots(el) {
      if (el.localName === 'circle') return 1;
      if (el.localName === 'use') return dots(svg.querySelector(el.getAttribute('href')));
      return [...el.children].reduce((sum, child) => sum + dots(child), 0);
    }
    return [...svg.querySelectorAll(':scope > g')].map(dots);
  });
  assert.deepEqual(count, [11,48]);
  const opacity = () => page.locator('.lost').evaluate(el=>Number(getComputedStyle(el).opacity));
  assert.equal(await opacity(),1);
  await check('.periods');
  assert.ok(await opacity() < .15);
  await check('.periods');
  assert.equal(await opacity(),1);
}

async function run(browser) {
  const errors = [];
  for (const javaScriptEnabled of [true,false]) {
    const page = await browser.newPage({javaScriptEnabled, reducedMotion:'reduce',
      colorScheme:javaScriptEnabled ? 'light':'dark'});
    page.on('pageerror', e => errors.push(e.message));
    await page.route('**/analytics.js*', route => route.abort());
    await page.goto(root.href);
    await page.locator('.site-nav summary',{hasText:'Research Programs'}).press('Enter');
    await page.locator('.site-nav a',{hasText:'From Curve Counts to Harmonic Forms'}).click();
    await page.waitForLoadState('load');
    assert.equal(page.url(),guide.href);
    assert.equal(await page.locator('h1').textContent(), 'From Curve Counts to Harmonic Forms');
    assert.ok(await page.locator('.harmonic-contours').evaluate(img=>img.complete && img.naturalWidth > 0));
    assert.deepEqual(await page.locator('.page-contents a').evaluateAll(links =>
      links.map(a=>a.hash.slice(1))), [...sections,'manuscripts']);
    await exercise(page);
    const firstSummary = page.locator('.focus summary').first();
    await firstSummary.press('Enter');
    assert.ok(await page.locator('.focus details p').first().isVisible());
    await firstSummary.press('Enter');
    await page.locator('main details').evaluateAll(items => items.forEach(item => item.open=true));
    for (const width of [1440,1120,900,821,820,768,621,620,390,375,320]) {
      await page.setViewportSize({width,height:840});
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      assert.ok(overflow <= 1, 'Horizontal overflow at '+width+'px by '+overflow+'px');
    }
    if (javaScriptEnabled) {
      const papers = await page.locator('.program-papers h3 a').evaluateAll(links =>
        links.map(a=>[a.href, a.closest('ol').previousElementSibling.querySelector('a').href]));
      const cited = await page.locator('.focus a[href^="/papers/"]').evaluateAll(links=>links.map(a=>a.href));
      assert.deepEqual(new Set(papers.map(([url])=>url)),new Set(cited));
      for (const [url,section] of papers) {
        await page.goto(url);
        const links = await page.locator('.paper-context a').evaluateAll(items=>items.map(a=>a.href));
        assert.ok(links.includes(section), 'Missing return to '+section+' on '+url);
        assert.ok(links.some(link=>link.startsWith(new URL(universal,root).href)), 'Missing home on '+url);
      }
      for (const source of ['/research/','/research/geometry/','/research/calabi-yau/',universal,physics]) {
        await page.goto(new URL(source,root).href);
        const targets = await page.locator('main a').evaluateAll(items=>items.map(a=>a.href));
        assert.ok(targets.includes(guide.href), 'Missing link on '+source);
      }
    }
    await page.close();
  }
  assert.deepEqual(errors,[]);
  console.log('Harmonic forms guide passed. Checked all five sections, four controls, eleven widths, both colour schemes, script-free use, incoming links and manuscript round trips.');
}

(async()=>{
  const browser = await chromium.launch(process.env.BROWSER_CHANNEL ? {channel:process.env.BROWSER_CHANNEL} : {});
  try { await run(browser); } finally { await browser.close(); }
})().catch(error=>{console.error(error); process.exitCode=1;});
