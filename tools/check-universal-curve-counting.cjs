// Exercise the margin figures on a local preview or the deployed site.
const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const root = new URL(process.argv[2] || 'http://127.0.0.1:8000');
const url = new URL('/research/calabi-yau/universal-curve-counting/',root);

async function figures(page) {
  const change = selector => page.locator(selector+' input').press('Space');
  const style = (selector, property) => page.locator(selector).first().evaluate(
    (el,key) => getComputedStyle(el)[key], property);
  const alpha = async selector => Number(await style(selector,'opacity'));
  const accent = await style('.cover .lower','fill');
  assert.equal(await page.locator('.quartics use').count(),13);
  assert.equal(await alpha('.doubled'),0);
  await change('.cover');
  assert.equal(await alpha('.doubled'),1);
  const heights = await page.locator('.cover circle').evaluateAll(nodes =>
    nodes.map(node=>parseFloat(getComputedStyle(node).cy)));
  assert.ok(heights.every(y=>y===0));
  await change('.cover');

  assert.equal(await style('.around','stroke'),accent);
  await change('.circles');
  assert.equal(await style('.across','stroke'),accent);
  assert.notEqual(await style('.around','stroke'),accent);
  assert.match(await page.locator('.circles figcaption').innerText(),/curve times a plane/);
  await change('.circles');

  assert.equal(await alpha('.fixed-sheet'),1);
  await change('.spectral-crossing');
  assert.equal(await alpha('.fixed-sheet'),0);
  assert.ok(await page.locator('.without-sheet').isVisible());
  await change('.spectral-crossing');

  await change('.monomials');
  assert.ok(await alpha('.monomials .higher')<.1);
  assert.deepEqual(await page.locator('.monomials text').evaluateAll(texts=>
    texts.filter(el=>!el.closest('.higher')).map(el=>el.textContent)), ['1','x','y']);
  await change('.monomials');

  for (const [i,value] of ['0','−2','−24'].entries()) {
    if (i) await page.locator('.degree-options input:checked').press('ArrowRight');
    assert.equal(await page.locator('.degree-outcome strong:visible').textContent(),'0 → '+value);
    const upper = await page.locator('.degree-test circle').evaluateAll(dots =>
      dots.filter(dot=>dot.getBoundingClientRect().y===dots[0].getBoundingClientRect().y).length);
    assert.equal(upper,2+i);
  }
  await page.locator('#degrees-40').press('Home');
  assert.equal(await page.locator('.lifts circle').count(),37);
  const groups = await page.locator('.lifts .supported').evaluateAll(dots =>
    [0,1,2].map(i=>dots.filter(dot=>Math.floor(dot.cx.baseVal.value/110)===i).length));
  assert.deepEqual(groups,[3,3,2]);
  await change('.lifts');
  assert.ok(await alpha('.vanishing')<.1);
  assert.equal(await alpha('.supported'),1);
  await change('.lifts');
  assert.deepEqual(await page.locator('.cycles td').allTextContents(),['5','−52','322','2','−15','2']);
}

async function run(browser) {
  for (const javaScriptEnabled of [true,false]) {
    const page = await browser.newPage({javaScriptEnabled,reducedMotion:'reduce',
      colorScheme:javaScriptEnabled?'light':'dark'});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.route('**/analytics.js*',r=>r.abort());
    await page.goto(url.href);
    assert.equal(await page.locator('.focus > header > .calculation').count(),9);
    assert.equal(await page.locator('.program-hero .calculation').count(),0);
    assert.deepEqual(await page.locator('.focus').evaluateAll(items=>items.map(s=>s.id)),
      await page.locator('.page-contents a:not([href="#manuscripts"])').evaluateAll(links=>links.map(a=>a.hash.slice(1))));
    if (!javaScriptEnabled) await page.setViewportSize({width:390,height:844});
    await figures(page);
    await page.locator('main details').evaluateAll(items=>items.forEach(el=>el.open=true));
    for (const width of [1440,1280,1024,900,821,820,768,621,620,390,375,320]) {
      await page.setViewportSize({width,height:840});
      const layout=await page.evaluate(()=>({
        overflow:document.documentElement.scrollWidth-innerWidth,
        misplaced:[...document.querySelectorAll('.focus')].filter(section=>{
          const h=section.querySelector('header'), b=section.querySelector(':scope > div').getBoundingClientRect();
          const r=h.getBoundingClientRect(), f=h.querySelector('.calculation').getBoundingClientRect();
          return f.left<r.left-1 || f.right>r.right+1 || (innerWidth>820?
            r.right>b.left || getComputedStyle(h).position!=='sticky' : r.bottom>b.top+1);
        }).map(s=>s.id)
      }));
      assert.ok(layout.overflow<=1, width+'px has '+layout.overflow+'px of horizontal overflow');
      assert.deepEqual(layout.misplaced,[], 'Figure placement at '+width+'px');
    }
    assert.deepEqual(errors,[]);
    await page.close();
  }
  console.log('Universal curve counting passed. Nine figures, six keyboard interactions, twelve widths, both colour schemes and script-free reading checked.');
}
(async()=>{
  const browser=await chromium.launch(process.env.BROWSER_CHANNEL?{channel:process.env.BROWSER_CHANNEL}:{});
  try {await run(browser);} finally {await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
