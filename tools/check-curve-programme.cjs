// Run against the local preview with the same Playwright setup as check-site-header.cjs.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require('playwright');
const origin = process.argv[2] || 'http://127.0.0.1:8000';
const route = '/research/curves-particles-and-symmetry/';
const url = new URL(route, origin).href;
const title = 'Curves, Particles and Symmetry';

async function testDetector(page) {
  const plate = page.locator('#experiment');
  await page.locator('.curve-jumps [href="#experiment"]').click();
  assert.equal(page.url(), url+'#experiment');
  const time = plate.locator('#heat-time'), range = plate.locator('#heat-reach');
  const play = plate.locator('#heat-play'), reset = plate.locator('#heat-reset');
  const readings = plate.locator('.heat-reading b');
  const values = async (bound, free) => {
    assert.deepEqual(await readings.allTextContents(), [bound,free]);
    for (const slider of [time,range]) {
      const spoken = await slider.getAttribute('aria-valuetext');
      assert.ok(spoken.includes(bound) && spoken.includes(free));
    }
  };
  await values('86.5%', '52.0%');
  // Samples evaluated with Python math.erfc from section 2 of the survey.
  for (const [t,r,b,f] of [[0,20,'99.6%','99.5%'], [10,5,'47.0%','38.3%'],
    [21,15,'82.2%','69.4%'], [60,40,'98.2%','52.0%'], [120,1,'9.5%','0.2%'],
    [120,80,'>99.9%','14.0%']]) {
    await time.fill(String(t));
    await range.fill(String(r));
    await values(b,f);
  }
  assert.equal(await plate.locator('#heat-time-value').textContent(), '4,096');
  await range.press('Home');
  await values('0.0%', '0.0%');
  await reset.click();
  for (const svg of await plate.locator('svg').all()) {
    await svg.scrollIntoViewIfNeeded();
    const [start,end] = await svg.evaluate(el => [109,176.5].map(x => {
      const p = new DOMPoint(x,165).matrixTransform(el.getScreenCTM());
      return {x:p.x,y:p.y};
    }));
    await page.mouse.move(start.x,start.y);
    await page.mouse.down();
    await page.mouse.move(end.x,end.y,{steps:5});
    await page.mouse.up();
    await values('97.1%','78.4%');
    assert.deepEqual(await plate.locator('.heat-window').evaluateAll(nodes =>
      nodes.map(n=>n.width.baseVal.value)),[157.5,157.5]);
    await reset.click();
  }
  for (const order of ['time','range']) {
    const timeFirst = order === 'time';
    const first = timeFirst ? time : range, second = timeFirst ? range : time;
    const preset = plate.locator('[data-first="'+order+'"]');
    await first.press('End');
    if (timeFirst) await values('86.5%','0.0%');
    else await values('100.0%','100.0%');
    await second.press('End');
    await values('100.0%',timeFirst ? '0.0%' : '100.0%');
    assert.equal(await preset.getAttribute('aria-pressed'),'true');
    assert.equal(await plate.locator('.heat-gate[visibility="hidden"]').count(),2);
    await reset.click();
    await preset.click();
    await values('100.0%',timeFirst ? '0.0%' : '100.0%');
    assert.match(await plate.locator('.heat-verdict').textContent(),timeFirst ? /^One and zero/ : /^One and one/);
    await reset.click();
  }
  await play.click();
  await page.waitForFunction(() => document.querySelector('#heat-time').valueAsNumber > 40);
  await play.click();
  const paused = await time.inputValue();
  assert.ok(+paused > 40 && +paused < 121);
  assert.equal(await play.innerText(),'Let time pass');
  await time.fill('119');
  await play.click();
  await page.waitForFunction(() => document.querySelector('#heat-time').value === '121');
  await values('86.5%','0.0%');
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.getByRole('button',{name:'Start again',exact:true}).click();
  await values('99.6%','99.5%');
  await play.click();
  await values('86.5%','0.0%');
  await page.emulateMedia({reducedMotion:'no-preference'});
  await reset.click();
  await values('86.5%','52.0%');
  await plate.locator('summary').press('Enter');
  assert.ok(await plate.locator('a[href="what-belongs-to-a-curve.pdf#page=5"]').isVisible());
  await plate.locator('summary').press('Enter');
}

async function run(browser) {
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(origin);
  const story = page.locator('.feature[aria-labelledby="curve-programme"]');
  assert.equal(await story.locator('.curve-subtitle').textContent(),'From counting curves to the birth of particles');
  const paragraphs = await story.locator('.feature-copy .curve-subtitle ~ p').allTextContents();
  assert.equal(paragraphs.length,2);
  assert.match(paragraphs[0],/^A single curve can contribute infinitely many terms to a counting series\. Which of those terms belong together\? And what, ultimately, are we counting\?.*universal curve counting/);
  assert.match(paragraphs[1],/^In M-theory, two membranes can wrap the same tiny curve\./);
  const finalQuestion = 'How much of the identity of a geometric object survives its passage into physics?';
  assert.equal(await story.locator('.curve-reflection p').textContent(),finalQuestion);
  assert.deepEqual(await story.locator('.entry-links a').evaluateAll(items=>items.map(a=>a.getAttribute('href'))),
    [route,'https://www.youtube.com/watch?v=dx637lcOiAw']);
  const guides = page.locator('.feature[aria-labelledby="curve-programme"] + .curve-guides');
  const harmonicRoute = '/research/geometry/from-curve-counts-to-harmonic-forms/';
  assert.deepEqual(await guides.locator('a').evaluateAll(list=>list.map(a=>a.pathname)),
    ['/research/calabi-yau/universal-curve-counting/',route,harmonicRoute]);
  assert.deepEqual(await guides.locator('td').allTextContents(),[
    'Why are these numbers integers?',
    'What do these integers count, and when do the particles actually exist?',
    'Can we follow an individual geometric object into the quantum theory?'
  ]);
  for (const width of [320,390,760,761,820,821,1024,1440,1280]) {
    await page.setViewportSize({width,height:800});
    assert.ok(await story.evaluate(el=>el.scrollWidth<=el.clientWidth+1),'Homepage feature at '+width+'px');
    assert.ok(await guides.evaluate(el=>el.scrollWidth<=el.clientWidth+1),'Homepage guides at '+width+'px');
    assert.equal(await guides.locator('tbody td').first().evaluate(td=>getComputedStyle(td).display),
      width<=760?'block':'table-cell');
  }
  await page.locator('.site-nav summary', {hasText:'Research Programs'}).press('Enter');
  const focus = page.locator('.nav-submenu-heading', {hasText:'Focused guides'});
  const entry = focus.locator('+ li a');
  assert.equal(await entry.textContent(), title);
  await entry.click();
  assert.equal(page.url(), url);
  const chapters = ['integers', 'circles', 'states', 'spin', 'membranes'];
  assert.deepEqual(await page.locator('.curve-index li a').evaluateAll(links =>
    links.map(a=>a.hash.slice(1))), chapters);
  assert.deepEqual(await page.locator('.question').evaluateAll(sections =>
    sections.map(section=>section.id)), chapters);
  assert.equal(await page.getByText(finalQuestion, {exact:true}).count(), 1);
  assert.equal(await page.locator('#membranes .closing-question').textContent(), finalQuestion);
  const surface = page.locator('.curve-opening img');
  assert.equal(await surface.getAttribute('alt'), 'A curve with two handles');
  assert.ok(await surface.evaluate(img => img.complete && img.naturalWidth > 0));
  const aim = page.locator('.curve-opening .big-question + .curve-aim');
  assert.ok(await aim.isVisible());
  assert.match(await aim.textContent(), /^Gopakumar and Vafa .*protected count of particles.*whether a new particle had formed\?$/);
  assert.deepEqual(await page.locator('.opening-prose em').allTextContents(), [
    'why certain curve counts are integers.', 'what those integers count.', 'fundamentally different physical realities'
  ]);
  assert.equal(await page.locator('#conjectures .conjecture-intro a[href="#states"]').first().textContent(), 'ten classes');
  assert.deepEqual(await page.locator('#two-minus-twos .genus-sum b').allTextContents(),['−2s','+ 8s²','− 2s³']);
  assert.equal(await page.locator('#membranes .binding-possibilities dt').count(),3);
  await testDetector(page);
  assert.ok(await page.locator('#integers a[href="https://arxiv.org/pdf/hep-th/9812127#page=18"]').isVisible());
  assert.ok(await page.locator('#states a[href="https://arxiv.org/pdf/1507.02662#page=5"]').isVisible());
  assert.equal(await page.locator('.curve-opening input').count(), 0);
  assert.equal(await page.locator('.curve-opening + #readings + .small + #conjectures + #contents').count(), 1);
  assert.equal(await page.locator('#membranes + #experiment + #research-papers').count(), 1);
  assert.deepEqual(await page.locator('.curve-jumps a').evaluateAll(links =>
    links.map(a => a.hash)), ['#conjectures','#contents','#experiment','#research-papers']);
  assert.equal(await page.locator('h1').textContent(), title);
  assert.equal(await page.locator('h1 em').textContent(), 'Symmetry');
  assert.equal(await page.locator('h1 + .big-question').textContent(), 'How are new particles born?');
  const exhibit = page.locator('#states #collision');
  assert.equal(await exhibit.locator('h3').textContent(), 'How many ways can two points meet?');
  assert.equal(await page.locator('#release, #flight-law').count(), 0);
  const separation = exhibit.locator('#separation');
  const direction = exhibit.locator('#direction');
  // Normalize signed zero at the cardinal angles.
  const position = async selector => exhibit.locator(selector).evaluateAll(nodes =>
    nodes.map(el => [el.cx.baseVal.value + 0, el.cy.baseVal.value + 0]));
  const points = '.point-pair circle', mark = '.line-mark';
  const initialMark = await position(mark);
  await separation.press('Home');
  assert.equal(await exhibit.locator('#separation-value').textContent(), 'Coincident');
  assert.ok(await exhibit.locator('.point-pair line').isHidden());
  assert.deepEqual(await position(mark), initialMark);
  await direction.press('Home');
  assert.deepEqual(await position(mark), [[75,0]]);
  await direction.press('ArrowRight');
  assert.notDeepEqual(await position(mark), [[75,0]]);
  assert.deepEqual(await position(points), [[0,0],[0,0]]);
  await direction.press('End');
  assert.deepEqual(await position(mark), [[75,0]]);
  await separation.press('End');
  // A horizontal SVG line has zero bounding-box height even when painted.
  assert.equal(await exhibit.locator('.point-pair line').evaluate(el=>getComputedStyle(el).visibility), 'visible');
  assert.deepEqual(await position(points), [[165,0],[-165,0]]);
  // For each unoriented line, verify both the projected pair and the double angle.
  for (const angle of [0, 26, 45, 90, 135, 180]) {
    await direction.fill(String(angle));
    const a = Math.PI * angle / 180;
    const [u,v] = await position(points);
    const ends = await exhibit.locator('.point-pair line').evaluate(line =>
      [[line.x1.baseVal.value, line.y1.baseVal.value], [line.x2.baseVal.value, line.y2.baseVal.value]]);
    for (const [i,pt] of [u,v].entries()) {
      assert.ok(Math.hypot(ends[i][0]-pt[0], ends[i][1]-pt[1]) < .001);
    }
    const [[x,y]] = await position(mark);
    assert.ok(Math.abs(u[0] + v[0]) < .001 && Math.abs(u[1] + v[1]) < .001);
    assert.ok(Math.abs(v[0] - 165*Math.cos(a)) < .001 && Math.abs(v[1] + 60*Math.sin(a)) < .001);
    assert.ok(Math.abs(x - 75*Math.cos(2*a)) < .001 && Math.abs(y + 56.25*Math.sin(2*a)) < .001);
  }
  await exhibit.locator('summary').press('Enter');
  assert.ok(await exhibit.locator('details p').isVisible());
  await exhibit.locator('summary').press('Enter');
  await page.locator('.curve-jumps a[href="#conjectures"]').click();
  assert.equal(page.url(), url+'#conjectures');
  assert.deepEqual(await page.locator('.conjecture-name').allTextContents(), [
    'Three-dimensional mirror symmetry', 'Wrapped-membrane–Rozansky–Witten correspondence',
    'Canonical filtration conjecture'
  ]);
  const tests = page.locator('#conjectures details');
  assert.equal(await tests.count(), 3);
  const dualityLinks = page.locator('#mirror-symmetry details p a');
  assert.deepEqual(await dualityLinks.evaluateAll(links => links.map(link => link.pathname)), [
    '/papers/all-orders-circle-exchange/', '/papers/adhm-abjm-bethe-vacua/',
    '/papers/stable-pair-bethe-families/'
  ]);
  for (const test of await tests.all()) {
    const summary = test.locator('summary');
    await summary.press('Enter');
    const links = await test.locator('p a').all();
    assert.ok(links.length > 0);
    for (const link of links) assert.ok(await link.isVisible());
    await summary.press('Enter');
    for (const paragraph of await test.locator('p').all()) assert.ok(await paragraph.isHidden());
  }
  await page.locator('#wrapped-membrane a[href="#collision"]').click();
  assert.equal(page.url(), url+'#collision');
  for (const id of ['balance','moving-curves','symmetry','reduction']) {
    const detail = page.locator('#'+id);
    await detail.locator('summary').press('Enter');
    assert.ok(await detail.locator('p').first().isVisible());
    await detail.locator('summary').press('Enter');
  }
  const missing = await page.locator('main a[href^="#"]').evaluateAll(links =>
    links.map(link=>link.hash.slice(1)).filter(id=>!document.getElementById(id)));
  assert.deepEqual(missing, []);

  const starters = page.locator('.curve-studies ol a');
  const studies = await starters.evaluateAll(links => links.map(link => link.href));
  assert.equal(studies.length, 8);
  assert.deepEqual(studies.map(href=>new URL(href).pathname),[
    'integral-generators-threefold-curves','all-orders-circle-exchange',
    'genus-two-double','dirac-hilbert-schemes',
    'witten-genus-two-double','threshold-matrix-elements',
    'framed-wall-scattering','four-bound-states-fi-wall'
  ].map(slug=>'/papers/'+slug+'/'));
  assert.deepEqual(await page.locator('.reading-pair ol').evaluateAll(lists=>
    lists.map(el=>[el.start,el.children.length])), [[1,2],[3,2],[5,2],[7,2]]);
  assert.deepEqual(await page.locator('.reading-pair + .curve-next a').evaluateAll(links=>
    links.map(a=>a.pathname+a.hash)),[harmonicRoute,harmonicRoute+'#singlets']);
  assert.equal(new Set(studies).size, studies.length);
  assert.ok(await starters.evaluateAll(links => links.every(link => link.firstElementChild.textContent.trim())));
  const catalogue = page.locator('#complete-list');
  const toggle = catalogue.locator('summary');
  assert.match(await toggle.textContent(), /^All papers in this programme/);
  assert.ok(await catalogue.locator('ul').first().isHidden());
  await toggle.press('Enter');
  assert.ok(await catalogue.locator('ul').first().isVisible());
  const allPapers = await catalogue.locator('li a').evaluateAll(links => links.map(link => link.href));
  assert.equal(new Set(allPapers).size, allPapers.length);
  for (const href of studies) assert.ok(allPapers.includes(href), href);
  for (const href of allPapers) {
    assert.equal(new URL(href).origin, new URL(origin).origin);
    assert.equal((await page.request.head(href)).status(), 200, href);
  }
  const resources = page.locator('.curve-readings a');
  assert.equal(await resources.count(), 3);
  const film = resources.last();
  assert.equal(await film.getAttribute('href'), 'https://www.youtube.com/watch?v=dx637lcOiAw');
  assert.match(await film.innerText(), /Watch on YouTube/);
  assert.equal(await film.locator('.reading-size').textContent(), '10:20');
  const pdfs = await page.locator('.curve-readings a[type="application/pdf"]').evaluateAll(links => links.map(link => link.href));
  assert.deepEqual(pdfs, ['curves-particles-and-symmetry.pdf','what-belongs-to-a-curve.pdf'].map(name => url + name));
  for (const href of pdfs) {
    const response = await page.request.get(href);
    assert.equal(response.status(), 200);
    assert.match(response.headers()['content-type'], /^application\/pdf/);
    assert.ok((await response.body()).equals(fs.readFileSync(path.join(__dirname, '..', new URL(href).pathname))));
  }

  const button = page.locator('.double-cover button');
  const positions = () => page.locator('.traveller').evaluateAll(marks =>
    marks.map(el => { const m = el.transform.baseVal.consolidate().matrix; return [m.e, m.f]; }));
  const initial = await positions();
  for (const reducedMotion of ['reduce','no-preference']) {
    await page.emulateMedia({reducedMotion});
    await button.press('Enter');
    await page.locator('[role=status]', {hasText:'One turn'}).waitFor();
    assert.deepEqual(await positions(), [...initial].reverse());
    await button.press('Space');
    await page.locator('[role=status]', {hasText:'Two turns'}).waitFor();
    assert.deepEqual(await positions(), initial);
  }
  // The two powers of x^(-2)y switch roles. The shifted count on X' is 1 - 2.
  const values = id => page.locator('#'+id+' .sketch-values b').allTextContents();
  const exchange = page.locator('#exchange button');
  const rotation = () => page.locator('#exchange .x-circle, #exchange .y-circle')
    .evaluateAll(paths => paths.map(p => parseFloat(getComputedStyle(p).strokeWidth)));
  assert.deepEqual(await values('exchange'), ['−2','+1']);
  const [thin, thick] = await rotation();
  assert.ok(thin < thick);
  await exchange.press('Enter');
  assert.deepEqual(await rotation(), [thick,thin]);
  assert.deepEqual(await values('exchange'), ['−1','−2']);
  await exchange.press('Space');
  assert.deepEqual(await values('exchange'), ['−2','+1']);

  const advance = page.locator('#steps button').first();
  const markers = () => page.locator('#steps .chain-position:visible')
    .evaluateAll(nodes => nodes.map(mark => mark.x.baseVal.value));
  assert.deepEqual(await markers(), [38,38]);
  for (const x of [94,150]) {
    await advance.press('Enter');
    assert.deepEqual(await markers(), [x,x]);
  }
  await advance.press('Space');
  assert.deepEqual(await markers(), [206]);
  assert.deepEqual(await values('steps'), ['½ of top class','Zero']);
  assert.ok(await advance.isDisabled());
  assert.equal(await page.locator('#steps .chain-end:visible').count(), 2);
  await page.locator('#steps button').last().press('Enter');
  assert.deepEqual(await values('steps'), ['Start','Start']);
  assert.deepEqual(await markers(), [38,38]);

  // Check the integrated density and the cross-sectional area at the fixed ring.
  const slider = page.locator('#horn-scale');
  for (const [L, expected] of [[4,'63.2%'],[1,'98.2%'],[16,'22.1%'],[4,'63.2%']]) {
    if (L === 1 || L === 16) await slider.press(L === 1 ? 'Home' : 'End');
    else await slider.fill(String(L));
    assert.deepEqual(await values('horn'), ['100%', expected]);
    assert.equal(await slider.getAttribute('aria-valuetext'), L.toFixed(1)+' times, '+expected+' before the ring');
    const [cx, r] = await page.locator('#horn .gold-ring').evaluate(
      node => [node.cx.baseVal.value, node.ry.baseVal.value]);
    assert.equal(cx, 48);
    assert.ok(Math.abs(L * (r/107)**2 - Math.exp(-4/L)) < .00001);
  }
  for (const id of ['exchange','steps','horn']) {
    const figure = page.locator('#'+id);
    assert.ok(await figure.locator('svg').isVisible());
    await figure.locator('summary').press('Enter');
    assert.ok(await figure.locator('details p').first().isVisible());
  }

  const expected = await page.locator('.split-weights tbody tr').evaluateAll(rows => {
    const totals = Array(7).fill(0);
    rows.forEach((row,y) => Array.from(row.cells).slice(1).forEach((td,x) => {
      totals[x+2-y] += Number(td.textContent);
    }));
    return totals;
  });
  assert.deepEqual(expected,[1,0,2,4,2,0,1]);
  const rows = await page.locator('#ten .split-weights tbody tr').evaluateAll(rows =>
    rows.map(row => Array.from(row.cells).slice(1).map(cell=>Number(cell.textContent))));
  assert.deepEqual(rows,[[1,0,1,0,1],[0,0,4,0,0],[1,0,1,0,1]]);
  await page.locator('#ten-from-gauge-theory summary').click();
  assert.ok(await page.locator('#ten-from-gauge-theory p:last-child').isVisible());
  for (const width of [320,375,390,520,521,620,740,741,768,820,821,950,951,960,1024,1440]) {
    await page.setViewportSize({width,height:800});
    assert.ok(await page.locator('.reading-pair, .curve-next').evaluateAll(nodes=>
      nodes.every(el=>el.scrollWidth<=el.clientWidth+1)), 'Paired papers at '+width+'px');
    const centered = await page.locator('#membranes .curve-coda p').evaluateAll(paragraphs =>
      paragraphs.length === 3 && paragraphs.every(p => {
        // The site reserves a scrollbar gutter outside the page body.
        const body = document.body.getBoundingClientRect();
        const range = document.createRange();
        range.selectNodeContents(p);
        return getComputedStyle(p).textAlign === 'center' &&
          [...range.getClientRects()].every(line =>
            Math.abs((line.left + line.right - body.left - body.right) / 2) < 1);
      }));
    assert.ok(centered, 'Centered conclusion at '+width+'px');
    const frames = await page.locator('.heat-plot').evaluateAll(els => els.map(el=>el.getBoundingClientRect().toJSON()));
    assert.ok(width <= 680 ? frames[1].top >= frames[0].bottom-1 : frames[1].left >= frames[0].right-1,
      'Paired heat profiles at '+width+'px');
    assert.ok(await page.locator('.heat-plot, .heat-tools, .heat-dial, .heat-result, .heat-order').evaluateAll(els =>
      els.every(el=>el.scrollWidth<=el.clientWidth+1)), 'Detector controls at '+width+'px');
    const opening = await page.locator('.opening-prose').boundingBox();
    const drawing = await surface.boundingBox();
    const lead = await aim.boundingBox();
    assert.ok(await page.locator('#ten-from-gauge-theory').evaluate(el =>
      el.scrollWidth <= el.clientWidth + 1), 'Gauge theory calculation at '+width+'px');
    assert.ok(width <= 820 ? drawing.y >= lead.y + lead.height - 1 && drawing.y + drawing.height <= opening.y + 1 :
      drawing.x >= opening.x + opening.width - 1, 'Opening layout at '+width+'px');
    const diagram = await exhibit.boundingBox();
    const paragraph = await page.locator('#states p:has(a[href="#collision"])').boundingBox();
    const conclusion = await page.locator('#states > div:last-child').boundingBox();
    assert.ok(width <= 740 ?
      diagram.y >= paragraph.y + paragraph.height - 1 && diagram.y + diagram.height <= conclusion.y + 1 :
      diagram.x + diagram.width <= paragraph.x + 1, 'Collision layout at '+width+'px');
    assert.ok(await page.locator('.curve-sketch').evaluateAll(figures =>
      figures.every(figure => figure.scrollWidth <= figure.clientWidth + 1)), 'Figures at '+width+'px');
    const cards = await resources.evaluateAll(nodes => nodes.map(node => {
      const {top,bottom,left,right} = node.getBoundingClientRect();
      return {top,bottom,left,right};
    }));
    const conjecturesTop = await page.locator('#conjectures').evaluate(el => el.getBoundingClientRect().top);
    assert.ok(cards.every(card => card.bottom <= conjecturesTop), 'Readings above conjectures at '+width+'px');
    for (let i=1; i<cards.length; i++) {
      const a=cards[i-1], b=cards[i];
      assert.ok(width<=950 ? a.bottom<=b.top && a.left===b.left : a.right<=b.left && a.top===b.top, width+'px');
    }
    for (const [id,table] of [['total-weight','.total-weights'],['two-weights','.split-weights']]) {
      await page.locator('label[for="'+id+'"]').click();
      assert.ok(await page.locator(table).isVisible());
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1), width+'px');
      assert.ok(await page.locator('#ten').evaluate(figure =>
        figure.scrollWidth <= figure.clientWidth + 1), 'Table fit at '+width+'px');
      if (id === 'total-weight') {
        const actual = await page.locator(table+' td').evaluateAll(cells => cells.map(td=>Number(td.textContent)));
        assert.deepEqual(actual, expected);
      }
    }
  }
  const plain = await browser.newPage({javaScriptEnabled:false, viewport:{width:360,height:780}});
  await plain.goto(url);
  assert.ok(await plain.locator('.curve-opening img').isVisible());
  assert.equal(await plain.locator('#experiment svg:visible').count(),2);
  assert.equal(await plain.locator('#experiment input:visible, #experiment button:visible').count(),0);
  assert.deepEqual(await plain.locator('#experiment .heat-reading b').allTextContents(),['86.5%','52.0%']);
  await plain.locator('#experiment summary').click();
  assert.ok(await plain.locator('#experiment .heat-math a').isVisible());
  assert.ok(await plain.locator('#collision svg').isVisible());
  assert.ok(await plain.locator('#collision input').first().isHidden());
  await plain.locator('#collision summary').click();
  assert.ok(await plain.locator('#collision details p').isVisible());
  await plain.locator('#canonical-filtration summary').click();
  assert.ok(await plain.locator('#canonical-filtration details p').isVisible());
  await plain.locator('#complete-list summary').click();
  assert.ok(await plain.locator('#complete-list li a').last().isVisible());
  assert.ok(await plain.locator('.double-cover button').isHidden());
  assert.equal(await plain.locator('.curve-sketch svg:visible').count(), 3);
  assert.equal(await plain.locator('.sketch-controls:visible').count(), 0);
  assert.deepEqual(await plain.locator('.sketch-values b').allTextContents(),
    ['−2','+1','½ of top class','Zero','100%','63.2%']);
  assert.equal(await plain.locator('#steps .chain-end:visible').count(), 2);
  assert.equal(await plain.locator('#horn .horn-sections ellipse').count(), 52);
  assert.ok(await plain.locator('.split-weights').isVisible());
  await plain.locator('label[for=total-weight]').click();
  assert.ok(await plain.locator('.total-weights').isVisible());
  for (const source of [...studies, '/papers/ordinary-classes-hilbert-schemes/', '/papers/two-quaternionic-branches/', '/papers/elementary-characters/', '/papers/del-pezzo-periods/',
      '/', '/research/', '/research/calabi-yau/', '/research/calabi-yau/universal-curve-counting/', '/research/geometry/', '/research/physics/']) {
    await plain.goto(new URL(source,origin).href);
    const targets = await plain.locator('main a').evaluateAll(links => links.map(link=>link.href.split('#')[0]));
    assert.ok(targets.includes(url), 'Missing programme link from '+source);
  }
  assert.deepEqual(errors,[]);
  console.log('Homepage guide box, eight papers in four pairs, genus-two illustration, detector readings, dragging and both limit orders, five questions and ten states, two-point collision, all three conjectures, guide links, both PDFs, film, both ribbon turns, circle exchange, determinant chains, probability horn, reduced motion, sixteen viewport widths, weights and script-free reading passed.');
}

(async () => {
  const browser = await chromium.launch(process.env.BROWSER_CHANNEL ? {channel:process.env.BROWSER_CHANNEL} : {});
  try { await run(browser); } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1;});
