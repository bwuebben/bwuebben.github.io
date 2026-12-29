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

async function experiments(page, js) {
  const main = page.locator('.ucc-plate');
  const visible = selector => main.locator(selector + ':visible');
  const select = id => main.locator('label[for="'+id+'"]').click();
  const next = () => visible('button[data-study]').click();
  const panel = async name => {
    assert.equal(await visible('.ucc-panel').count(),1);
    assert.ok(await main.locator('.ucc-'+name).isVisible());
  };
  await panel('covers');
  assert.equal(await main.locator('.ucc-sweep').isVisible(),js);
  if (js) {
    for (const [i,fraction] of ['1','⅛','1⁄27','1⁄64'].entries()) {
      const d=i+1;
      await select('sheet-'+d);
      assert.equal(await visible('.ucc-answer').textContent(),'1 / '+d+'³ = '+fraction);
      assert.equal(await main.locator('.ucc-fibre circle:not([r="0"])').count(),d);
      for (let k=1;k<=d;k++) {
        await main.locator('.ucc-turn').press('Enter');
        const [x,y,target] = await main.evaluate(plate => {
          const p=plate.querySelector('.ucc-lift'), q=plate.querySelector('.ucc-image');
          return [p.cx.baseVal.value,p.cy.baseVal.value,q.cx.baseVal.value];
        });
        assert.ok(Math.abs(x-117-103*Math.cos(2*Math.PI*k/d))<.001);
        assert.ok(Math.abs(y-146+53*Math.sin(2*Math.PI*k/d))<.001);
        assert.equal(target,506);
      }
      await main.locator('.ucc-turn').press('Enter');
      assert.equal(await main.locator('input[type=range]').inputValue(),'0');
    }
    await main.locator('#ucc-angle').press('ArrowRight');
    assert.equal(await main.locator('.ucc-readout').textContent(),'1°');
    await next();
  } else {
    await main.locator('#see-covers').press('ArrowRight');
  }
  await panel('factors');
  assert.match(await visible('.when-scalar').last().textContent(),/22,026 \+ ⅔/);
  const offset = () => main.locator('.ucc-pair').evaluate(el=>
    new DOMMatrix(getComputedStyle(el).transform).e);
  assert.equal(await offset(),0);
  await main.locator('#scalar').press('ArrowRight');
  assert.equal(await offset(),260);
  assert.equal(await visible('.when-opposite').last().textContent(),'N');
  await select('scalar');
  assert.equal(await offset(),0);
  if(js) await next(); else await select('see-reflection');
  await panel('reflection');
  for(const [split,rows] of [
    ['unequal',[[0],[0,1,1,1,1,2]]],
    ['equal',[[-3,3],[-3,-2,-2,-2,-2,-1,0,0,0,0,1,2,2,2,2,3]]]
  ]) {
    await select(split);
    for(const [idx,axis] of ['behind','centre','ahead'].entries()) {
      await select(axis);
      const drawing=await visible('.weights-'+split).evaluate(group=>{
        const coords=cls=>[...group.querySelectorAll(cls+' circle')].map(dot=>{
          const centre=new DOMPoint(dot.cx.baseVal.value,dot.cy.baseVal.value).matrixTransform(dot.getCTM());
          const {x,y}=centre.matrixTransform(group.getCTM().inverse());
          return {w:Math.round(x/44)||0,row:y<150?0:1};
        });
        return [coords('.ucc-dots'),coords('.ucc-rings')];
      });
      const matches=rows.map((row,i)=>{
        const weights=dots=>dots.filter(pt=>pt.row===i).map(pt=>pt.w).sort((a,b)=>a-b);
        assert.deepEqual(weights(drawing[0]),row);
        const reflected=row.map(n=>2*(idx-1)-n).reverse().map(n=>n||0);
        assert.deepEqual(weights(drawing[1]),reflected);
        return row.every((n,k)=>n===reflected[k]);
      });
      const verdict=matches[0]?(matches[1]?'both':'first'):(matches[1]?'second':'neither');
      assert.equal(await visible('.ucc-reflection .ucc-result p').count(),1);
      assert.ok(await main.locator('.when-'+verdict).isVisible());
    }
  }
  if(js) await next(); else await select('see-covers');
  await panel('covers');
}

async function routes(page) {
  assert.equal(await page.locator('.ucc-topic').count(),4);
  assert.equal(await page.locator('.ucc-topic[open]').count(),0);
  assert.equal(await page.locator('.ucc-topic .focus').count(),8);
  assert.equal(await page.locator('.ucc-reading li').count(),6);
  assert.equal(await page.locator('.ucc-next').getAttribute('href'),'/research/curves-particles-and-symmetry/');
  for (const anchor of ['adhm-abjm-bethe-vacua','triple-curve','area-recovery','branch-zero-cycles']) {
    await page.goto(url.href+'#'+anchor);
    const target=page.locator('#'+anchor);
    await target.waitFor({state:'visible',timeout:4500});
    assert.ok(await target.evaluate(el=>el.closest('.ucc-topic').open));
  }
  await page.goto(url.href+'#manuscripts');
  await page.locator('main details').evaluateAll(items=>items.forEach(el=>el.open=true));
}

async function run(browser) {
  for (const javaScriptEnabled of [true,false]) {
    const page = await browser.newPage({javaScriptEnabled,reducedMotion:'reduce',
      colorScheme:javaScriptEnabled?'light':'dark'});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.route('**/analytics.js*',r=>r.abort());
    await page.goto(url.href);
    assert.equal(await page.locator('main > .focus > header > .calculation').count(),7);
    assert.equal(await page.locator('.focus > header > .calculation').count(),15);
    assert.equal(await page.locator('.program-hero .calculation').count(),0);
    assert.deepEqual(await page.locator('main > section[id]:not(#manuscripts)').evaluateAll(items=>items.map(s=>s.id)),
      await page.locator('.page-contents a:not([href="#manuscripts"])').evaluateAll(links=>links.map(a=>a.hash.slice(1))));
    if (!javaScriptEnabled) await page.setViewportSize({width:390,height:844});
    await experiments(page, javaScriptEnabled);
    await routes(page);
    await figures(page);
    for (const width of [1440,1280,1024,900,821,820,768,621,620,390,375,320]) {
      await page.setViewportSize({width,height:840});
      for(const panel of ['covers','factors','reflection']) {
        await page.locator('label[for=see-'+panel+']').click();
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),
          panel+' overflows at '+width+'px');
      }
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
  console.log('Universal curve counting passed. Seven chapters, four topic guides, fifteen margin figures, all three experiments, twelve widths, both colour schemes and script-free reading checked.');
}
(async()=>{
  const browser=await chromium.launch(process.env.BROWSER_CHANNEL?{channel:process.env.BROWSER_CHANNEL}:{});
  try {await run(browser);} finally {await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
