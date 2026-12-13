// Serve the local build under the production origin in an isolated browser.
// Fulfil every request locally and intercept the Google tag without contacting Google.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const root = path.resolve(__dirname, '..');
const origin = 'https://bwuebben.github.io';
const stream = require('../site.json').google_analytics_id;
const { papers } = require('../data/papers.json');
const routes = [...fs.readFileSync(path.join(root,'sitemap.xml'),'utf8').matchAll(/<loc>(.*?)<\/loc>/g)]
  .map(m => new URL(m[1]).pathname);
const mime = {'.html':'text/html', '.css':'text/css', '.js':'text/javascript',
  '.jpg':'image/jpeg', '.webp':'image/webp', '.png':'image/png', '.svg':'image/svg+xml', '.json':'application/json'};
function fileAt(route) {
  return path.join(root, route.endsWith('/') ? route + 'index.html' : route);
}
async function main() {
  assert.match(stream, /^G-[A-Z0-9]+$/, 'Configure a stream in site.json before testing');
  for (const route of routes) {
    const html = fs.readFileSync(fileAt(route), 'utf8');
    assert.equal(html.split('data-measurement-id="' + stream + '"').length, 2, route);
    assert.ok(!html.includes('googletagmanager.com'), route);
  }
  const browser = await chromium.launch(process.env.BROWSER_CHANNEL ? {channel:process.env.BROWSER_CHANNEL} : {});
  const hits = [], unexpected = [], errors = [];
  try {
    const context = await browser.newContext({serviceWorkers:'block'});
    await context.route('**/*', async route => {
      const url = new URL(route.request().url());
      if (url.origin === 'https://www.googletagmanager.com' && url.pathname === '/gtag/js') {
        hits.push(url.searchParams.get('id'));
        return route.fulfill({contentType:'text/javascript', body:'/* test stub */'});
      }
      if (url.origin !== origin) {
        unexpected.push(url.href);
        return route.abort();
      }
      const file = fileAt(url.pathname);
      if (!file.startsWith(root + path.sep) || !fs.existsSync(file)) return route.fulfill({status:404,body:''});
      return route.fulfill({path:file,contentType:mime[path.extname(file)] || 'application/octet-stream'});
    });
    const page = await context.newPage();
    page.setDefaultTimeout(4000);
    page.on('pageerror', e => errors.push(e.message));
    const status = page.locator('.analytics-notice');
    const pagePath = '/papers/spectral-cover-poles/';
    await page.goto(origin + pagePath + '?q=test-secret#abstract');
    for (const width of [320,390,768,1360]) {
      await page.evaluate(() => window.scrollTo(0,0));
      await page.setViewportSize({width,height:820});
      await page.emulateMedia({colorScheme:width===390?'dark':'light'});
      assert.ok(await status.isVisible());
      assert.ok(await status.evaluate(el => el.scrollWidth <= el.clientWidth));
      if (process.env.SCREENSHOTS) await page.screenshot({path:path.join(process.env.SCREENSHOTS,width+'.png')});
    }
    await page.getByRole('button',{name:'Decline'}).click();
    await page.reload();
    assert.ok(!await status.isVisible());
    assert.deepEqual(hits, []);
    assert.equal(await page.evaluate(() => typeof window.dataLayer),'undefined');
    await page.getByRole('link',{name:'Privacy and cookie settings'}).click();
    await page.getByRole('button',{name:'Allow'}).click();
    assert.match(await status.innerText(), /are allowed/);
    assert.deepEqual(hits, []);
    await page.goto(origin + pagePath + '?q=test-secret#abstract', {referer:origin + '/papers/?q=hidden'});
    assert.deepEqual(hits,[stream]);
    const commands = () => page.evaluate(() => window.dataLayer.map(args => [...args]));
    const config = (await commands()).filter(c=>c[0]==='config');
    assert.equal(config.length,1);
    assert.equal(config[0][2].page_location,origin + pagePath);
    assert.equal(config[0][2].page_referrer,origin);
    assert.equal(config[0][2].allow_google_signals,false);
    assert.equal(config[0][2].allow_ad_personalization_signals,false);
    const sequence = await commands();
    assert.deepEqual(sequence.slice(0,4).map(c=>c[0]),['consent','set','js','config']);
    assert.deepEqual(sequence[1][1],config[0][2]);
    assert.equal(sequence[1][1].cookie_expires,180*86400);
    assert.equal(sequence.filter(c=>c[1]==='page_view').length,0);
    const clickLinks = () => page.evaluate(() => {
      document.addEventListener('click', e => e.preventDefault());
      for (const a of document.querySelectorAll('main a[href]')) a.click();
    });
    await clickLinks();
    const events = (await commands()).filter(c=>c[0]==='event');
    assert.deepEqual(events.map(c=>c[1]),['paper_pdf_click','github_pdf_click','zenodo_click','zenodo_click']);
    assert.ok(events.every(c=>c[2].paper_id==='spectral-cover-poles'));
    await page.goto(origin+'/papers/?q=test-secret');
    await clickLinks();
    const catalogue = (await commands()).filter(c=>c[0]==='event');
    assert.ok(!JSON.stringify(await commands()).includes('test-secret'));
    for (const paper of papers) {
      const clicks = catalogue.filter(c=>c[2].paper_id===paper.slug);
      assert.ok(clicks.some(c=>c[1]===paper.archive.name.toLowerCase()+'_click'),paper.slug);
      if (paper.resources.some(r=>r.url.endsWith('.pdf') && r.url.includes('github.com/')))
        assert.ok(clicks.some(c=>c[1]==='github_pdf_click'),paper.slug);
    }
    const settings = await context.newPage();
    await settings.goto(origin + '/privacy/');
    await context.addCookies(['_ga', '_ga_'+stream.slice(2)].flatMap(name=>[
      {url:origin, name, value:'host'},
      {domain:'.bwuebben.github.io', path:'/', name, value:'domain', secure:true}
    ]));
    await settings.getByRole('button',{name:'Decline'}).click();
    await page.waitForFunction(id=>window['ga-disable-'+id],stream);
    assert.deepEqual((await context.cookies()).filter(c=>c.name.startsWith('_ga')),[]);
    const before = hits.length;
    await page.reload();
    assert.equal(hits.length,before);
    await page.evaluate(() => localStorage.clear());
    await page.reload();
    await page.getByRole('button',{name:'Allow'}).click();
    await page.waitForFunction(() => window.dataLayer?.length);
    for (const paper of papers) {
      await page.goto(origin + '/papers/' + paper.slug + '/');
      await clickLinks();
      const clicks = (await commands()).filter(c=>c[0]==='event');
      const pdf = clicks.filter(c=>c[1]==='paper_pdf_click');
      assert.equal(pdf.length, paper.pdf ? 1 : 0, paper.slug);
      if (paper.pdf) assert.equal(pdf[0][2].link_url, origin + '/papers/' + paper.slug + '/paper.pdf');
      assert.ok(clicks.every(c=>c[2].paper_id===paper.slug),paper.slug);
    }
    const blocked = await context.newPage();
    await blocked.addInitScript(()=>{
      Object.defineProperty(window,'localStorage',{get(){throw new Error('Storage unavailable');}});
    });
    const previous = hits.length;
    await blocked.goto(origin + '/');
    await blocked.getByRole('button',{name:'Allow'}).click();
    assert.ok((await blocked.locator('.analytics-notice').innerText()).includes('Analytics is off'));
    assert.equal(hits.length,previous);
    assert.deepEqual(errors,[]);
    assert.deepEqual(unexpected,[]);
    console.log(routes.length + ' pages, ' + papers.length + ' catalogue records, consent, withdrawal, page and link events passed. Google requests intercepted.');
  } finally { await browser.close(); }
}
main().catch(e=>{console.error(e); process.exitCode=1;});
