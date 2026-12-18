// Check the shared tag against the local build. No requests leave the test browser.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require('playwright');
const root = path.resolve(__dirname, '..');
const origin = 'https://bwuebben.github.io';
const local = 'http://127.0.0.1:8000';
const id = require('../site.json').google_analytics_id;
const {papers} = require('../data/papers.json');
const routes = Array.from(fs.readFileSync(path.join(root,'sitemap.xml'),'utf8')
  .matchAll(/<loc>(.*?)<\/loc>/g), m => new URL(m[1]));
const fileAt = url => path.join(root, url.pathname, url.pathname.endsWith('/') ? 'index.html' : '');

async function checkPaperLinks(page) {
  // Exercise the actual reading buttons, including the ones built by the catalogue.
  const clickAll = selector => page.evaluate(selector => {
    document.addEventListener('click', e => e.preventDefault(), true);
    return Array.from(document.querySelectorAll(selector), a => {
      const start = window.dataLayer.length;
      a.click();
      return [a.href, window.dataLayer.slice(start).map(args => [...args])];
    });
  }, selector);
  const expected = new Map();
  for (const p of papers) {
    if (p.pdf) expected.set(origin + '/papers/' + p.slug + '/paper.pdf', ['paper_pdf_click', p.slug]);
    expected.set(p.archive.url, [p.archive.name.toLowerCase() + '_click', p.slug]);
    for (const resource of p.resources) {
      if (resource.url.startsWith('https://github.com/') && resource.url.endsWith('.pdf'))
        expected.set(resource.url, ['github_pdf_click', p.slug]);
    }
  }
  function check(links) {
    const found = new Set();
    for (const [href, events] of links) {
      const destination = expected.get(href.split('#')[0]);
      if (!destination) {
        assert.deepEqual(events, [], href);
        continue;
      }
      const [name, slug] = destination;
      assert.deepEqual(events, [['event', name, {paper_id:slug}]], href);
      found.add(href);
    }
    return found;
  }
  await page.goto(origin + '/papers/?sort=title&q=private');
  const buttons = await clickAll('main .record-actions a');
  assert.equal(buttons.length, papers.length);
  assert.equal(check(buttons).size, papers.length);
  const catalogue = check(await clickAll('main .entry-note a[href]'));
  const paperLinks = new Set();
  for (const p of papers) {
    assert.ok(catalogue.has(p.archive.url), p.slug);
    await page.goto(origin + '/papers/' + p.slug + '/');
    for (const href of check(await clickAll('main a[href]'))) paperLinks.add(href);
  }
  assert.deepEqual(paperLinks, new Set(expected.keys()));
  await page.goto(origin + '/conifold-lab/');
  const references = await clickAll('a[href^="https://arxiv.org/"]');
  assert.ok(references.length > check(references).size, 'Other authors must be excluded');
}

async function main() {
  assert.match(id, /^G-[A-Z0-9]+$/);
  assert.ok(routes.length);
  for (const url of routes) {
    const html = fs.readFileSync(fileAt(url), 'utf8');
    const scripts = [...html.matchAll(/<script defer src="([^"]+)" data-measurement-id="([^"]+)"/g)];
    assert.equal(scripts.length, 1, url.href);
    assert.equal(scripts[0][2], id);
    assert.equal(new URL(scripts[0][1], url).pathname, '/assets/analytics.js');
    assert.ok(!html.includes('googletagmanager.com'), url.href);
    const notices = [...html.matchAll(/<a href="([^"]+)">Privacy<\/a>/g)];
    assert.equal(notices.length, 1, url.href);
    assert.equal(new URL(notices[0][1], url).href, origin+'/privacy/');
  }

  const browser = await chromium.launch(process.env.BROWSER_CHANNEL ? {channel:process.env.BROWSER_CHANNEL} : {});
  try {
    const context = await browser.newContext({serviceWorkers:'block'});
    const tags = [], unexpected = [], errors = [];
    await context.route('**/*', route => {
      const url = new URL(route.request().url());
      if (url.origin === 'https://www.googletagmanager.com' && url.pathname === '/gtag/js') {
        tags.push([url.searchParams.get('id'), route.request().headers().referer]);
        return route.fulfill({contentType:'text/javascript', body:'/* intercepted */'});
      }
      if (![origin,local].includes(url.origin)) {
        unexpected.push(url.href);
        return route.abort();
      }
      const file = fileAt(url);
      if (!file.startsWith(root + path.sep) || !fs.existsSync(file)) return route.fulfill({status:404,body:''});
      return route.fulfill({path:file});
    });
    const page = await context.newPage();
    page.on('pageerror', e => errors.push(e.message));
    const settings = () => page.evaluate(() => window.dataLayer?.map(args => [...args]));
    await page.goto(local + '/');
    assert.equal(await settings(), undefined);
    assert.equal(tags.length, 0);
    const paper = '/papers/spectral-cover-poles/';
    await page.goto(origin + paper + '?q=private#abstract', {referer:'https://example.org/secret?query=private'});
    assert.deepEqual(tags, [[id,origin+'/']]);
    const commands = await settings();
    assert.deepEqual(commands.map(c => c[0]), ['consent','set','js','config']);
    assert.deepEqual(commands[0][2], {ad_storage:'denied', ad_user_data:'denied', ad_personalization:'denied'});
    assert.equal(commands[3][1], id);
    const options = commands[3][2];
    assert.equal(options.page_location, origin + paper);
    assert.equal(options.page_referrer, 'https://example.org');
    assert.equal(options.allow_google_signals, false);
    assert.equal(options.allow_ad_personalization_signals, false);
    assert.equal(options.cookie_domain, 'bwuebben.github.io');
    assert.equal(options.cookie_expires, 180 * 86400);
    assert.equal(options.cookie_update, false);
    assert.equal(await page.locator('.analytics-notice, #analytics-choice').count(), 0);
    const navigation = await page.evaluate(() => {
      const link = document.querySelector('a.paper-download');
      const results = [];
      for (const [type,button] of [['click',0],['auxclick',1],['auxclick',2]]) {
        link.addEventListener(type, e => {
          results.push(e.defaultPrevented);
          e.preventDefault();
        }, {once:true});
        link.querySelector('span').dispatchEvent(new MouseEvent(type,{bubbles:true,cancelable:true,button}));
      }
      return results;
    });
    assert.deepEqual(navigation, [false,false,false]);
    const click = ['event','paper_pdf_click',{paper_id:'spectral-cover-poles'}];
    assert.deepEqual((await settings()).slice(commands.length), [click,click]);
    const preference = (allow, lifetime) => page.evaluate(([allow, lifetime]) => {
      localStorage.setItem('research-analytics-v1', JSON.stringify({allow,until:Date.now()+lifetime}));
    }, [allow, lifetime]);
    await preference(false, 60000);
    await page.reload();
    assert.equal(await settings(), undefined);
    assert.equal(tags.length, 1);
    await preference(false, -1);
    await page.goto(origin + '/papers/?q=private');
    assert.equal(tags.length, 2);
    assert.ok(!JSON.stringify(await settings()).includes('private'));
    await preference(true, 60000);
    await page.goto(origin + '/');
    assert.equal(tags.length, 3);
    await page.addInitScript(id => { window['ga-disable-'+id] = true; }, id);
    await page.reload();
    assert.equal(await settings(), undefined);
    assert.equal(tags.length, 3);
    const reader = await context.newPage();
    reader.on('pageerror', e => errors.push(e.message));
    await checkPaperLinks(reader);
    assert.deepEqual(unexpected, []);
    assert.deepEqual(errors, []);
    console.log(routes.length + ' pages and ' + papers.length + ' papers checked. Link events, URL filtering, opt-outs, privacy links and tag configuration passed.');
  } finally { await browser.close(); }
}
main().catch(error => {console.error(error); process.exitCode=1;});
