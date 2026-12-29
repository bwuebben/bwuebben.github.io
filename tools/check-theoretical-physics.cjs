// Check the generated selections and the cross-subject reading routes in a served build.
const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const {papers} = require('../data/papers.json');
const {papers: selection} = require('../data/physics-ranking.json');
const names = new Map(papers.map(p => [p.slug, p.title]));
const root = new URL(process.argv[2] || 'http://127.0.0.1:8000');
const guide = '/research/theoretical-physics/';
const highlights = '/papers/physics-ranking/';
const widths = [1440, 1120, 851, 850, 768, 711, 710, 620, 390, 375, 320];

async function checkWidths(page) {
  for (const width of widths) {
    await page.setViewportSize({width,height:800});
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    assert.ok(overflow <= 1, page.url() + ' overflow at ' + width);
  }
}

async function checkEmission(page) {
  const slider = page.locator('#emitted');
  await slider.press('Home');
  for (const [n,bits] of [0,1,2,3,2,1,0].entries()) {
    if (n) await slider.press('ArrowRight');
    assert.equal(await page.locator('.qubits .released').count(), n);
    assert.equal(await page.locator('.bonds path:not(.complete)').count(), bits);
    assert.equal(await page.locator('.emission output').textContent(), n+' of 6 · '+bits+(bits === 1 ? ' bit' : ' bits'));
    const before = await page.locator('.emission svg').evaluate(svg => {
      const cut = svg.querySelector('.cut').getBoundingClientRect().x;
      return Array.from(svg.querySelectorAll('circle')).filter(dot => dot.getBoundingClientRect().right < cut).length;
    });
    assert.equal(before, n);
  }
}

async function run(browser) {
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto(new URL('/papers/',root).href);
  await checkWidths(page);
  const intro = page.locator('.catalogue-intro');
  assert.ok(await intro.locator('a[href="mathematics-ranking/"]').isVisible());
  await intro.getByText('Highlights of my work in theoretical physics').click();
  assert.equal(new URL(page.url()).pathname,highlights);
  await checkWidths(page);
  const rows = await page.locator('.ranked-papers li').evaluateAll(items => items.map(li =>
    [li.querySelector('.rank-number').textContent,li.querySelector('a').pathname,
      li.querySelector('a').textContent,li.querySelector('p').textContent]));
  assert.deepEqual(rows,selection.map(({slug,significance},i)=>[String(i+1),'/papers/'+slug+'/',names.get(slug),significance]));
  await page.locator('.ranking-intro a').click();
  assert.equal(new URL(page.url()).pathname,guide);
  assert.equal(await page.locator('main a[href="'+highlights+'"]').count(),2);
  const targets = await page.locator('#contents a').evaluateAll(links=>links.map(a=>a.hash.slice(1)));
  assert.deepEqual(targets,['geometry','curves','duality','black-holes']);
  assert.deepEqual(targets,await page.locator('.physics-topic').evaluateAll(items=>items.map(s=>s.id)));
  const subjects = await page.locator('.physics-reading').evaluateAll(groups=>groups.map(group=>{
    const id = group.dataset.subject;
    const target = document.getElementById(id);
    return [id, target?.closest('.physics-topic')?.id, group.closest('.physics-topic').id];
  }));
  assert.deepEqual(subjects.map(([id])=>id),['photons','scattering','particles','circles','threshold','vacua','radiation']);
  for (const [id,actual,expected] of subjects) assert.equal(actual,expected,id);
  assert.equal(await page.locator('#curves .physics-wall').count(),1);
  const routes = await page.locator('.physics-topic aside a').evaluateAll(links=>links.map(a=>
    [a.pathname,a.textContent,a.closest('.physics-reading').dataset.subject]));
  const byPath = new Map(routes.map(([path,,id])=>[path,id]));
  assert.equal(byPath.size,routes.length);
  for (const [,path] of rows) assert.ok(byPath.has(path),path);
  for (const summary of await page.locator('main summary').all()) await summary.press('Enter');
  assert.equal(await page.locator('.physics-topic aside a:visible').count(),routes.length);
  await checkWidths(page);
  await checkEmission(page);
  await page.locator('.back-to-contents').click();
  assert.equal(new URL(page.url()).hash, '#contents');
  await page.emulateMedia({colorScheme:'dark'});
  await page.locator('#contents a[href="#black-holes"]').click();
  await checkEmission(page);

  const plain = await browser.newPage({javaScriptEnabled:false,viewport:{width:320,height:720}});
  await plain.goto(root.href);
  await plain.locator('.site-nav summary',{hasText:'Research Programs'}).press('Enter');
  await plain.locator('.site-nav a',{hasText:'Theoretical physics'}).click();
  assert.equal(new URL(plain.url()).pathname,guide);
  assert.ok(await plain.locator('#emitted').isHidden());
  assert.ok(await plain.locator('.emission svg').isVisible());
  assert.equal(await plain.locator('.physics-topic aside a').count(),routes.length);
  for (const [path,title,id] of routes) {
    assert.equal(names.get(path.split('/')[2]),title);
    const response = await plain.goto(new URL(path,root).href);
    assert.ok(response.ok(),path);
    const contexts = await plain.locator('.paper-context a').evaluateAll(links=>links.map(a=>a.pathname+a.hash));
    assert.ok(contexts.length >= 2 && contexts.includes(guide+'#'+id),path);
    assert.ok(await plain.evaluate(()=>document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1),path);
  }
  assert.deepEqual(errors,[]);
  console.log(rows.length+' selections, '+targets.length+' themes, '+subjects.length+' subjects, '+routes.length+' paper routes, '+widths.length+' widths, all six emissions, keyboard and script-free reading passed.');
}

(async () => {
  const browser = await chromium.launch(process.env.BROWSER_CHANNEL ? {channel:process.env.BROWSER_CHANNEL} : {});
  try { await run(browser); } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
