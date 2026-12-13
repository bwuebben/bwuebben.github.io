(() => {
  'use strict';
  const M = window.CountModel;
  const $ = id => document.getElementById(id);
  const number = id => Number($(id).value);
  const text = (id, value) => { $(id).textContent = value; };
  const {sin, cos, PI} = Math;
  const rad = a => a * PI / 180;
  const signed = n => (n < 0 ? '−' : n > 0 ? '+' : '') + Math.abs(n).toFixed(2);
  const fraction = s => s.replace('-', '−');
  const fmt = n => n.toLocaleString('en-US');
  const buttons = key => document.querySelectorAll('[data-' + key + ']');
  function mark(key, value) {
    buttons(key).forEach(b => b.setAttribute('aria-pressed', String(b.dataset[key] === String(value))));
  }
  function listen(key, action) {
    buttons(key).forEach(b => b.addEventListener('click', () => action(b.dataset[key])));
  }
  function draw(id, svg) { $(id).innerHTML = svg; }
  const xy = p => p.map(n => n.toFixed(2)).join(',');
  const path = (points, attrs) => '<path d="M' + points.map(xy).join('L') + '" ' + attrs + '/>';
  const circle = ([x,y],r,attrs) => '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" '+attrs+'/>';
  const label = ([x,y],s,attrs='') => '<text x="'+x+'" y="'+y+'" text-anchor="middle" '+attrs+'>'+s+'</text>';
  const sample = (n, fn) => Array.from({length:n+1}, (_,i) => fn(i/n));

  // Orthographic projection of a ring torus. Each meridian is clipped at
  // the two points where its normal is perpendicular to the viewing ray.
  const tilt = .59, spin = -.23, R = 184, r = 56;
  function project(u,v) {
    const radius = R+r*cos(v);
    const x = radius*sin(u), y = radius*cos(u)*sin(tilt)-r*sin(v)*cos(tilt);
    return [280+x*cos(spin)-y*sin(spin),168+x*sin(spin)+y*cos(spin)];
  }
  const middle = u => Math.atan2(sin(tilt),cos(tilt)*cos(u));
  function engrave() {
    const edge = t => sample(112, s => {
      const u = s*2*PI;
      return project(u, middle(u)+t*PI/2);
    });
    let ink = path([...edge(-1),...edge(1).reverse()], 'fill="var(--sea-light)"');
    for (let i=0;i<32;i++) {
      const offset = (i-16)/16;
      ink += path([...edge(offset), ...edge(offset+1/16).reverse()],
        'fill="var(--sea-dark)" opacity="'+(0.08+0.65*(offset-.19)**2)+'"');
    }
    let grid = '';
    for (let j=0;j<84;j++) {
      const u = j*2*PI/84;
      grid += path(sample(36,t=>project(u,middle(u)+(t-.5)*PI)), '');
    }
    for(let j=0;j<44;j++) {
      const v = j*2*PI/44;
      let segment = [];
      for (const u of sample(320,t=>t*2*PI)) {
        if (cos(v)*cos(u)*cos(tilt)+sin(v)*sin(tilt) >= 0) segment.push(project(u,v));
        else if (segment.length) { grid+=path(segment,''); segment=[]; }
      }
      if (segment.length) grid+=path(segment,'');
    }
    ink+='<g fill="none" stroke="var(--sea)" stroke-width=".72" opacity=".58">'+grid+'</g>';
    for (const t of [-1,1]) ink+=path(edge(t),'fill="none" stroke="var(--sea)" stroke-width="1.2"');
    draw('surface',ink);
  }

  const onTorus = step => project(step*PI/50, .78);
  let onlyRank = false;
  function showFamily() {
    const step = number('position'), f = M.fibre(step), at = step === 0;
    const theta = onTorus(0), dot = onTorus(step);
    const curve = sample(90,t=>onTorus(t*40-20));
    let line = path(curve,'fill="none" stroke="var(--light)" stroke-width="7"')+
      path(curve,'fill="none" stroke="var(--accent)" stroke-width="3.5"');
    line+=circle(theta,10,'fill="var(--light)" stroke="var(--ink)" stroke-width="2"');
    line+=path([theta,[theta[0]+6,282],[theta[0]+32,300]],'stroke="var(--ink)" stroke-width="1.2" fill="none"');
    line+=label([theta[0]+52,309],at?'L = Θ':'Θ');
    line+=circle(dot,7.5,'class="movable"');
    if (!at) {
      const end = [dot[0]-13,dot[1]-58];
      line+=path([dot,end],'stroke="var(--accent)" stroke-width="1.6"');
      line+=label([end[0],end[1]-8],'L','font-style="italic"');
    }
    draw('trail',line);
    for (const id of ['surface','trail']) $(id).toggleAttribute('hidden',onlyRank);
    $('rank-only').toggleAttribute('hidden',!onlyRank);
    $('rank-dot').setAttribute('cx',280+step*11.6);
    $('local').hidden = onlyRank;
    text('forget', onlyRank ? 'Restore the family' : 'Show only the count');
    $('forget').setAttribute('aria-pressed',String(onlyRank));
    text('theta',at ? 'Move away from Θ' : 'Land on Θ');
    text('z-value','z = '+signed(f.z));
    $('position').setAttribute('aria-valuetext',at?'Zero, at theta':signed(f.z));
    text('sections',onlyRank?'?':f.h0);
    text('obstructions',onlyRank?'?':f.h1);
    text('jump',onlyRank ? 'The index is zero. From this number alone you cannot tell whether a section appeared.' :
      at ? 'Both spaces now have dimension one. The index is still zero.' :
        'Both spaces have dimension zero. Move to Θ and watch the two terms change together.');
    text('torus-desc',onlyRank?'The path has become a flat graph at zero.':at?'The two markers coincide at the trivial bundle.':'The selected line bundle is away from the marked point Θ.');
    text('det-value','|z| = '+f.determinant.toFixed(2));
    const x = 150+step*7.1, y = 68-3*Math.abs(step);
    $('det-dot').setAttribute('cx',x);
    $('det-dot').setAttribute('cy',y);
    $('det-rule').setAttribute('d','M'+x+' 68V'+y);
  }
  $('position').oninput=showFamily;
  $('theta').onclick=()=>{ $('position').value=number('position')===0 ? 12 : 0; showFamily(); };
  $('forget').onclick=()=>{ onlyRank=!onlyRank; showFamily(); };
  // Select the nearest position on the marked arc. The slider also works
  // with a keyboard and remains available when the chart is collapsed.
  function drag(event) {
    const p = new DOMPoint(event.clientX,event.clientY).matrixTransform($('torus').getScreenCTM().inverse());
    let step=0, best=Infinity;
    for (let i=-20;i<=20;i++) {
      const [x,y]=onlyRank ? [280+i*11.6,164] : onTorus(i);
      const d=Math.hypot(p.x-x,p.y-y);
      if (d<best) { best=d; step=i; }
    }
    $('position').value=step;
    showFamily();
  }
  $('torus').onpointerdown=e=>{ $('torus').setPointerCapture(e.pointerId); drag(e); };
  $('torus').onpointermove=e=>{ if($('torus').hasPointerCapture(e.pointerId)) drag(e); };

  // The two weights act on different complex lines at the same angle.
  let scalar = true;
  function showTurn() {
    const degrees = number('turn');
    const {weights} = M.triple(number('genus'),scalar);
    const colours = ['var(--sea)','var(--accent)'];
    let grid='', rays='';
    weights.forEach((weight,i)=>{
      const cx = i ? 394 : 146, cy = 104, colour=colours[i];
      const position = (angle,r) => [cx+r*cos(rad(angle)),cy-r*sin(rad(angle))];
      for(let j=0;j<36;j++) grid+=path([position(10*j,78),position(10*j,j%3?82:86)],'class="axis"');
      grid+=circle([cx,cy],78,'class="axis"');
      grid+=path([[cx-94,cy],[cx+94,cy]],'class="axis"')+path([[cx,cy-94],[cx,cy+94]],'class="axis"');
      const a = degrees * weight, tip = position(a,78);
      rays+=path(sample(120,t=>position(t*a,78)),'stroke="'+colour+'" stroke-width="4" fill="none"');
      rays+=path([[cx,cy],tip],'stroke="'+colour+'" stroke-width="2"');
      rays+=circle(tip,6,'fill="'+colour+'"');
      rays+=label([cx,224],(i?'Second':'First')+' line · '+(weight>0?'+1':'−1'));
      const arrow=weight*45;
      rays+=path(sample(25,t=>position(weight*(t*45),50)),'fill="none" stroke="'+colour+'" stroke-width="2"');
      rays+=path([position(arrow-weight*9,45),position(arrow,50),position(arrow-weight*9,55)],'stroke="'+colour+'" stroke-width="2" fill="none"');
    });
    draw('orbit-lines',grid);
    draw('orbit-rays',rays);
    text('turn-label',degrees+'°');
    text('orbit-title','The two normal lines rotate through '+degrees+' degrees '+(scalar?'together.':'in opposite directions.'));
  }
  function showWeights() {
    const g = number('genus'), info = M.triple(g,scalar);
    mark('action',scalar?'equal':'opposite');
    mark('genus',g);
    text('genus-label',g);
    text('denominator',fmt(info.denominator));
    const note = !scalar ? 'The opposite-weight triple is integral in every genus shown.' :
      info.power ? 'The least multiplier is 3 to the power '+info.power+', giving denominator '+fmt(info.denominator)+'.' :
      'The scalar triple is integral here.'+(info.bound>1?' The numerator cancels the possible denominator of '+info.bound+'.':'');
    text('power','Genus '+g+'. '+note);
    for (const bar of $('bars').children) {
      const genus = Number(bar.value), m = M.triple(genus,scalar);
      bar.setAttribute('aria-pressed',String(g===genus));
      bar.style.setProperty('--step',m.power);
      bar.querySelector('b').textContent=m.denominator;
    }
    showTurn();
  }
  function selectGenus(g) { $('genus').value = g; showWeights(); }
  for(let g=2;g<=17;g++) {
    const bar=document.createElement('button');
    bar.type='button';
    bar.value=g;
    bar.innerHTML='<span class="sr">Denominator </span><b></b><i></i><span class="sr"> for genus </span><span>'+g+'</span>';
    bar.onclick=()=>selectGenus(g);
    $('bars').append(bar);
  }
  $('turn').oninput=showTurn;
  $('genus').oninput=showWeights;
  listen('action',value=>{ scalar=value==='equal'; showWeights(); });
  listen('genus',selectGenus);

  function showFraction(count) {
    const {integer, remainder} = M.compactShift(count);
    const part = ['0','⅓','⅔'][remainder];
    mark('count',count);
    text('shift','+'+fmt(integer)+(remainder ? ' + '+part : ''));
    text('residue',(count===-14 ? 'Geometric example. ' : 'Arithmetic test only. ')+
      (remainder ? 'Adding any integer leaves fractional part '+part+'.' : 'The correction is integral because three divides the count.'));
  }
  listen('count',value=>showFraction(Number(value)));

  let cover='double';
  function showCover() {
    const x = number('base-point')/100, a = number('angle');
    const state = M.sheets(cover,x,a);
    const original = M.sheets(cover,x,0);
    mark('cover',cover);
    mark('angle',a);
    text('angle-label',a+'°');
    text('base-label','x = '+x.toFixed(2));
    text('cover-formula',state.equation);
    const scale = p => [260+121*p.x,155-121*p.y];
    const colours = ['var(--accent)','var(--sea)','var(--ochre)'];
    const radius = 121*original.points[0].x;
    let plane = circle([260,155],radius,'class="guide-line"');
    if(x>0) {
      const ring = Math.min(13,radius*.42);
      for(const p of original.points) {
        plane+=circle(scale(p),ring,'fill="var(--paper)" stroke="var(--ink)" stroke-width="1.6"');
      }
      state.points.forEach((p,i)=>{
        const point=scale(p);
        plane+=circle(point,ring*.64,'fill="'+colours[i]+'" stroke="var(--paper)" stroke-width="1.5"');
        const angle = rad(a)+i*2*PI/state.cycle;
        const offset = i===state.cycle ? [0,32] : [28*cos(angle),-25*sin(angle)+6];
        if (i!==state.cycle || radius>50) plane+=label([point[0]+offset[0],point[1]+offset[1]],'ABC'[i]);
      });
    } else {
      for(let i=state.degree-1;i>=0;i--) plane+=circle([260,155],7+i*6,'fill="'+colours[i]+'" stroke="var(--paper)" stroke-width="2"');
      plane+=label([260,110],state.degree+' coincident points');
    }
    draw('points',plane);
    // Local real section x=y^n. The other plot includes all complex roots.
    const sx = 116+170*x;
    let curve = path(sample(160,t=>{
      const y=t*2.02-1.01;
      return [116+170*y**state.cycle,78.5-64*y];
    }).filter(([u])=>u>6),'fill="none" stroke="var(--sea)" stroke-width="2.6"');
    if(cover==='crossing') curve+=path([[9,78.5],[300,78.5]],'stroke="var(--ochre)" stroke-width="2.6"');
    curve+=path([[sx,5],[sx,152]],'class="guide-line"');
    for(const p of original.points) {
      if(Math.abs(p.y)<1e-9) curve+=circle([sx,78.5-64*p.x],4.6,'class="movable"');
    }
    draw('slice-curves',curve);
    let title, result;
    if(!x) {
      title='One point, multiplicity '+state.degree;
      result=cover==='crossing'?'The zero section meets the double cover here. The two components cross even though the fibre shows only one location.':
        'The sheets meet at a ramification point. The cover itself is smooth here. Move away from zero to distinguish the sheets.';
    } else if (!state.preserved) {
      title='The sets differ.';
      result=cover==='cyclic'?'A half-turn cannot preserve three equally spaced points on a circle. Try 120°, or keep 180° and change the cubic.':
        'The two outer points miss their rings.'+(cover==='crossing'?' The centre stays fixed.':'')+' Try 180°.';
    } else if (a===0||a===360) {
      title='Every point returns.';
      result='The identity fixes each point individually. Try a shorter turn to find a nontrivial symmetry.';
    } else if (cover==='cyclic') {
      title=a===120?'A → B → C → A':'A → C → B → A';
      result='The three sheets cycle. A rotation of order three can preserve the smooth cubic without fixing any of these points.';
    } else {
      title=cover==='double'?'A ↔ B':'A ↔ B, C stays fixed';
      result=cover==='double'?'The sheets exchange places. The unordered pair has returned, although neither individual point has.':
        'The third sheet is the zero section. Move the base point to zero to see where it meets the double cover.';
    }
    text('permutation',title);
    text('result',result);
    text('fibre-title',state.equation+' at x = '+x+', rotated '+a+' degrees. '+title);
    text('slice-title',state.equation+' with the fibre at x = '+x+'. Only real roots are shown.');
    text('challenge',!x?'Separate the sheets':cover==='double'?'Try a cyclic cubic':cover==='cyclic'?'Try a crossing cubic':'Meet at x = 0');
  }
  let turnFrame;
  function stopTurn() { cancelAnimationFrame(turnFrame); }
  function rotateTo(end) {
    stopTurn();
    const start = number('angle'), then = performance.now();
    const duration = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : Math.abs(end-start)*3;
    function frame(now) {
      const u = duration ? Math.min(1,Math.max(0,(now-then)/duration)) : 1;
      $('angle').value=Math.round(start+(end-start)*u*u*(3-2*u));
      showCover();
      if(u<1) turnFrame=requestAnimationFrame(frame);
    }
    frame(then);
  }
  $('challenge').onclick=()=>{
    stopTurn();
    if(!number('base-point')) $('base-point').value=64;
    else if(cover==='crossing') $('base-point').value=0;
    else cover=cover==='double'?'cyclic':'crossing';
    $('angle').value=180;
    showCover();
  };
  listen('cover',value=>{stopTurn();cover=value;showCover();});
  listen('angle',value=>rotateTo(Number(value)));
  $('angle').oninput=$('base-point').oninput=()=>{stopTurn();showCover();};
  let kappa = '1/3';
  function showJet() {
    const terms = M.jet(...kappa.split('/').map(Number));
    const include = $('include-jet').checked;
    mark('kappa',kappa);
    text('coefficient',fraction(include ? terms.full : terms.omitted));
    text('jet-description',include ? 'Full coefficient. The second jet contributes '+terms.correction+'.':
      'Incomplete calculation. Restoring '+terms.correction+' gives '+terms.full+'.');
  }
  listen('kappa',value=>{kappa=value;showJet();});
  $('include-jet').onchange=showJet;

  engrave();
  showFamily();
  showWeights();
  showFraction(-14);
  showCover();
  showJet();
  $('main').classList.add('ready');
})();
