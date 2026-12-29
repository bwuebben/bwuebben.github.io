// Run against a locally served build or the deployed site.
const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const root = new URL(process.argv[2] || 'http://127.0.0.1:8000');
const guide = new URL('/research/geometry/from-curve-counts-to-harmonic-forms/', root);
const sections = ['seven-copies','circle-exchange','clusters','higgs-fields','periods','singlets','wavefunction'];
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

async function checkTriple(page, scripted) {
  const triple=page.locator('#singlets');
  assert.ok(await triple.locator('.singlet-question').isVisible());
  await triple.locator('summary').press('Enter');
  const table=await triple.locator('tbody tr').evaluateAll(rows =>
    rows.map(row=>Array.from(row.cells).slice(1).map(cell=>Number(cell.innerText))));
  assert.deepEqual(table, [[6,6,0],[19,19,0],[32,32,0],[59,11,48],[32,0,32],[19,0,19],[6,0,6]]);
  assert.deepEqual(await triple.locator('tfoot td').allTextContents(), ['173','68','105']);
  await triple.locator('summary').press('Enter');
  assert.equal(await triple.locator('.form-plate').isVisible(),scripted);
  if (!scripted) return;
  const tabs=triple.locator('.form-steps button'), next=triple.locator('.form-next');
  const weight=triple.locator('#form-weight'), angle=triple.locator('#line-angle');
  const counts=async()=>triple.locator('.form-dot').evaluateAll(dots=>{
    const active=dots.filter(d=>d.r.baseVal.value>0);
    const centers=active.map(dot=>new DOMPoint(0,0).matrixTransform(dot.getCTM()));
    // No two dimensions should be drawn on top of one another.
    const unique=new Set(centers.map(p=>[p.x,p.y].join(',')));
    return [active.length,unique.size,active.filter(d=>d.classList.contains('outline')).length];
  });
  assert.deepEqual(await counts(),[173,173,0]);
  for (let i=0;i<7;i++) {
    await weight.fill(String(i-3));
    assert.equal(await triple.locator('.form-dot.ochre').count(),table[i][0]);
    assert.ok((await weight.getAttribute('aria-valuetext')).endsWith('rank '+table[i][1]));
  }
  const svg=triple.locator('.form-scene svg');
  await svg.click();
  assert.equal(await weight.inputValue(),'0');
  await next.hover();
  assert.ok(await next.evaluate(button => {
    const style=getComputedStyle(button);
    const ink=getComputedStyle(document.body).backgroundColor;
    return style.color===ink && style.color!==style.backgroundColor;
  }), 'Next stays legible on hover');
  await next.press('Enter');
  assert.deepEqual(await counts(),[59,59,0]);
  assert.equal(await triple.locator('.form-dot.ochre').count(),12);
  await next.press('Space');
  assert.deepEqual(await counts(),[59,59,48]);
  await triple.locator('.form-filter input').press('Space');
  assert.deepEqual(await counts(),[59,59,11]);
  await next.click();
  assert.deepEqual(await counts(),[12,12,1]);
  await next.click();
  await angle.press('Home');
  const formula=triple.locator('.form-ink .ink-title.ochre').first();
  assert.equal(await formula.textContent(),'A');
  await angle.fill('90');
  assert.equal(await formula.textContent(),'B');
  await angle.press('End');
  assert.equal(await formula.textContent(),'A');
  await svg.scrollIntoViewIfNeeded();
  const point=await svg.evaluate(el=>{
    const p=new DOMPoint(276,110).matrixTransform(el.getScreenCTM());
    return [p.x,p.y];
  });
  await page.mouse.click(...point);
  assert.ok(Math.abs(Number(await angle.inputValue())-45)<=1);
  await triple.locator('.form-back').click();
  assert.equal(await tabs.nth(3).getAttribute('aria-pressed'),'true');
  await tabs.last().click();
  await next.click();
  assert.deepEqual(await counts(),[173,173,0]);
  assert.equal(await angle.inputValue(),'30');
  assert.equal(await tabs.first().getAttribute('aria-pressed'),'true');
  assert.ok(await triple.locator('.form-back').isDisabled());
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
    const question = 'Why should three points in a plane know anything about a curve?';
    assert.equal(await page.locator('.program-hero .harmonic-question').textContent(),question);
    assert.equal(await page.getByText(question,{exact:true}).count(),1);
    assert.match(await page.locator('.harmonic-intro p').first().textContent(),/seven times in Hitchin cohomology.*seven times among square-integrable harmonic forms/);
    assert.deepEqual(await page.locator('#seven-copies > div > p a').evaluateAll(items=>items.slice(0,2).map(a=>a.pathname+a.hash)),
      [universal,physics+'#conjectures']);
    assert.deepEqual(await page.locator('#marked-curve a').evaluateAll(items=>items.map(a=>a.getAttribute('href'))),
      [physics+'#triple-question','#singlets','#periods']);
    assert.ok(await page.locator('#wavefunction .harmonic-identity').isVisible());
    await exercise(page);
    await checkTriple(page,javaScriptEnabled);
    const firstSummary = page.locator('.focus summary').first();
    await firstSummary.press('Enter');
    assert.ok(await page.locator('.focus details p').first().isVisible());
    await firstSummary.press('Enter');
    await page.locator('main details').evaluateAll(items => items.forEach(item => item.open=true));
    for (const width of [1440,1120,900,821,820,768,621,620,390,375,320]) {
      await page.setViewportSize({width,height:840});
      if (javaScriptEnabled) {
        for (const tab of await page.locator('.form-steps button').all()) {
          await tab.click();
          assert.ok(await page.locator('.form-plate, .form-buttons, .form-steps button').evaluateAll(nodes =>
            nodes.every(el=>el.scrollWidth <= el.clientWidth+1)), 'Triple controls at '+width+'px');
          assert.ok(await page.locator('.form-scene svg').evaluate(svg=>
            Array.from(svg.querySelectorAll('text')).every(text=>{
              const r=text.getBoundingClientRect(), plot=svg.getBoundingClientRect();
              return r.left>=plot.left-1 && r.right<=plot.right+1 &&
                r.top>=plot.top-1 && r.bottom<=plot.bottom+1;
            })), 'Labels within plot at '+width+'px');
        }
      }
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
  console.log('Harmonic forms guide passed. Checked the introduction, six sections and closing reflection, the first four controls, all seven weights, the 48 periods, the singlet line, eleven widths, both colour schemes, script-free use, incoming links and manuscript round trips.');
}

(async()=>{
  const browser = await chromium.launch(process.env.BROWSER_CHANNEL ? {channel:process.env.BROWSER_CHANNEL} : {});
  try { await run(browser); } finally { await browser.close(); }
})().catch(error=>{console.error(error); process.exitCode=1;});
