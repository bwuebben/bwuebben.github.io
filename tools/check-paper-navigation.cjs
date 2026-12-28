// Run against a served build, as for check-site-header.cjs.
'use strict';
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const { papers } = require('../data/papers.json');
const reading = require('../data/paper-reading.json');
const base = new URL('/papers/', process.argv[2] || 'http://127.0.0.1:8000');

async function checkSearch(page) {
  await page.goto(base.href);
  const input = page.locator('#paper-search');
  await input.waitFor();
  const queries = papers.map(p => [p.title, p.catalogue_anchor, false]);
  const identifiers = new Set();
  for (const p of papers) {
    for (const archive of [p.archive, ...(p.archive_history || [])]) {
      for (const doi of [archive?.doi, archive?.version_doi].filter(Boolean)) {
        identifiers.add(doi);
        for (const q of [doi, 'https://doi.org/' + doi, doi.replace(/^.*?\/[a-z]+\./i, '')]) {
          queries.push([q, p.catalogue_anchor, true]);
        }
      }
      if (archive?.url) queries.push([archive.url, p.catalogue_anchor, true]);
    }
  }
  const misses = await page.evaluate(queries => {
    const input = document.querySelector('#paper-search');
    const rows = [...document.querySelectorAll('#catalogue-results li[id]')];
    const misses = [];
    for (const [q, id, unique] of queries) {
      input.value = q;
      input.dispatchEvent(new Event('input', {bubbles: true}));
      const hits = rows.filter(row => !row.closest('[hidden]')).map(row => row.id);
      if (!hits.includes(id) || (unique && hits.length !== 1)) misses.push({q, id, hits});
    }
    return misses;
  }, queries);
  assert.deepEqual(misses, []);
  console.log(papers.length + ' full titles and ' + identifiers.size + ' archive identifiers passed.');

  await page.goto(base.href + '?q=HYM');
  const results = page.locator('#catalogue-results li[id]:visible');
  async function search(q) {
    await input.fill(q);
    return results.evaluateAll(rows => rows.map(row => row.id));
  }
  for (const [short, long] of [['HYM', 'Hermitian–Yang–Mills'], ['GW', 'Gromov-Witten'],
    ['PT', 'stable pairs'], ['PT theory', 'stable-pair'], ['CY', 'Calabi Yau'],
    ['AF', 'Atiyah-Floer'], ['HN', 'Harder–Narasimhan'], ['HE', 'Hermitian–Einstein'],
    ['HRP', 'hierarchical risk parity'], ['LLV', 'Looijenga–Lunts–Verbitsky'],
    ['AI', 'artificial intelligence'], ['LLM', 'large language models'], ['M-theory', 'M theory']]) {
    const hits = await search(short);
    assert.ok(hits.length, short);
    assert.deepEqual(hits, await search(long), short);
  }
  assert.ok(!(await search('PT')).includes('small-dolbeault-stability-walls'));
  const ai = await search('AI');
  assert.ok(ai.includes('ai-native-asset-manager'));
  assert.ok(!ai.includes('traceless-characters-instanton-gradings'), 'AI should not match chain');
  assert.ok(!ai.includes('compact-higgs-finite-planck'), 'AI should not match a subscript');
  assert.ok((await search('LLMs')).includes('validation-bottleneck'));
  assert.ok(!(await search('M-theory')).includes('traceless-characters-instanton-gradings'));
  assert.deepEqual(await search('https://arxiv.org/pdf/2612.13019v1.pdf'), ['all-orders-circle-exchange']);
  await input.fill('10.48550/arXiv.2612.13019');
  await page.selectOption('#catalogue-sort', 'archive');
  await page.reload();
  assert.equal(await input.inputValue(), '10.48550/arXiv.2612.13019');
  assert.equal(await results.count(), 1);
  await page.locator('#clear-search').click();
  assert.equal(await results.count(), papers.length);
  await page.goto(base.href + '?subject=markets&q=HYM');
  assert.equal(await results.count(), 0);
  await page.locator('#reset-catalogue').click();
  assert.equal(await results.count(), papers.length);
}

async function checkCurveSubjects(page) {
  // The programme crosses the Physics and Calabi–Yau guides. Its focused
  // reading list is an independent check on which papers the old URL returns.
  await page.goto(new URL('/research/calabi-yau/universal-curve-counting/', base).href);
  const expected = await page.locator('#manuscripts h3 a').evaluateAll(links => links.map(a => a.pathname).sort());
  assert.ok(expected.length);
  await page.goto(base.href + '?subject=curve-counting');
  const titles = page.locator('#catalogue-results .entry-title a:visible');
  const paths = () => titles.evaluateAll(links => links.map(a => a.pathname).sort());
  assert.deepEqual(await paths(), expected);
  const fields = await page.locator('[data-field-section]:visible').evaluateAll(
    sections => sections.map(section => section.dataset.fieldSection));
  assert.equal(fields.length, 6);
  const individual = [];
  for (const field of fields) {
    await page.locator('nav a[data-field="' + field + '"]').click();
    assert.equal(new URL(page.url()).searchParams.get('subject'), field);
    individual.push(...await paths());
  }
  assert.deepEqual(individual.sort(), expected);
  await page.locator('#curve-reading a[data-field="curve-counting"]').click();
  assert.deepEqual(await paths(), expected);
  await page.setViewportSize({width: 320, height: 680});
  await page.selectOption('#catalogue-subject', 'bps-states');
  const selection = page.locator('#catalogue-selection');
  assert.match(await selection.innerText(), /supersymmetric quantum mechanics/);
  assert.ok(await selection.evaluate(el => el.scrollWidth <= el.clientWidth && el.scrollHeight <= el.clientHeight));
  console.log(expected.length + ' curve-counting papers across six subjects and the combined view passed.');
}

async function checkReading(page) {
  const path = url => new URL(url).pathname + new URL(url).hash;
  let count = 0;
  for (const p of papers) {
    await page.goto(new URL(p.slug + '/', base).href);
    const article = page.locator('article');
    const choices = reading[p.slug];
    assert.ok(choices?.length, p.slug);
    const links = await article.locator('.paper-suggestions a').evaluateAll(as => as.map(a => a.pathname));
    assert.deepEqual(links, choices.map(item => '/papers/' + item.paper + '/'), p.slug);
    count += links.length;
    const all = new Set((await article.locator('a').evaluateAll(as => as.map(a => a.href))).map(path));
    for (const item of p.related) assert.ok(all.has(path(item.url)), p.slug + ' lost ' + item.url);
    const more = article.locator('.paper-reading summary');
    if (await more.count()) {
      await more.press('Enter');
      assert.ok(await article.locator('.paper-related').isVisible(), p.slug);
    }
    assert.ok(await article.locator('.paper-reading').evaluate(el => el.scrollWidth <= el.clientWidth + 1), p.slug);
  }
  console.log(count + ' suggestions and all previous related links passed without JavaScript.');
}

(async () => {
  const browser = await chromium.launch(process.env.BROWSER_CHANNEL ? {channel: process.env.BROWSER_CHANNEL} : {});
  try {
    const catalogue = await browser.newPage();
    await checkSearch(catalogue);
    await checkCurveSubjects(catalogue);
    const phone = await browser.newPage({javaScriptEnabled: false, viewport: {width: 320, height: 660}});
    await phone.goto(base.href);
    assert.equal(await phone.locator('#catalogue-results .entry-title a:visible').count(), papers.length);
    await checkReading(phone);
  } finally {
    await browser.close();
  }
})().catch(err => {console.error(err); process.exitCode = 1;});
