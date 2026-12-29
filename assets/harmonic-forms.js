// The balanced triple at determinant power zero, survey §§7–8.
// Dots keep their places in the bookkeeping as we regroup dimensions.
// Their positions do not specify a basis or a comparison map.
(() => {
  const plate = document.querySelector('#singlets .form-plate');
  if (!plate) return;
  const find = selector => plate.querySelector(selector);
  const svg = find('svg'), ink = find('.form-ink'), field = find('.form-dots');
  const steps = [...plate.querySelectorAll('.form-steps button')];
  const periods = find('.form-filter input'), angle = find('#line-angle');
  const next = find('.form-next'), back = find('.form-back');
  const weight = find('#form-weight');
  const table = Array.from(document.querySelectorAll('.form-table tbody tr'), row =>
    Array.from(row.cells, cell=>cell.textContent));
  const weights = table.map(row=>Number(row[1]));
  const centers = [37,111,207,330,453,549,623];
  // The 59-dimensional middle weight contains 47 dimensions in longer
  // strings, eleven ordinary singlet lifts and one singlet in the kernel.
  const middle = weights.slice(0,3).reduce((a,b)=>a+b,0);
  const single = middle + 47;
  const missing = single + 11;
  let active = 0, layer, needle, dial, formula;
  const tau = Math.PI*2;
  function make(parent,name,props,text) {
    const el = document.createElementNS('http://www.w3.org/2000/svg',name);
    for (const [key,value] of Object.entries(props)) el.setAttribute(key,value);
    if (text !== undefined) el.textContent = text;
    parent.append(el);
    return el;
  }
  const dots = Array.from({length:weights.reduce((a,b)=>a+b,0)}, () =>
    make(field,'circle',{class:'form-dot',r:0}));
  function dot(i,x,y,r,colour,open=false) {
    const el = dots[i];
    el.setAttribute('class','form-dot '+colour+(open?' outline':''));
    el.style.transform = 'translate('+x+'px,'+y+'px)';
    el.setAttribute('r',r);
    el.style.opacity = 1;
  }
  const group = (x,y,colour) => make(layer,'g',{transform:'translate('+x+' '+y+')',class:colour});
  const text = (g,x,y,s,c='') => make(g,'text',{x,y,class:c},s);
  const line = (g,d,opacity=.45,width=1) => make(g,'path',{d,opacity,'stroke-width':width});
  const circle = (g,r,opacity=.5,width=1) => make(g,'circle',{r,opacity,'stroke-width':width});
  function position(k,n,r,phase=0) {
    const a = tau*k/n + phase;
    return [r*Math.sin(a),-r*Math.cos(a)];
  }
  // Intersecting circles distinguish the measured subspaces from the
  // thin construction lines. They don't encode any additional weights.
  function rose(g,r,n,shade=.2) {
    for(let i=0;i<n;i++) {
      const [cx,cy] = position(i,n,r*.49);
      make(g,'circle',{cx,cy,r:r*.51,opacity:shade,'stroke-width':.85});
    }
  }
  function ticks(g,r,n) {
    for (let k=0;k<n;k++) {
      line(g,'M'+position(k,n,r)+'L'+position(k,n,r+(k%5?4:10)),.56,k%5 ? .95 : 1.55);
    }
  }
  function ring(start,count,cx,cy,radius,size,colour,phase=0,open=false) {
    for(let k=0;k<count;k++){
      const [x,y]=position(k,count,radius,phase);
      dot(start+k,cx+x,cy+y,size,colour,open);
    }
  }
  function caption(title,body,description) {
    find('.form-observation h3').textContent=title;
    find('.form-observation p').textContent=body;
    find('title').textContent=title;
    find('desc').textContent=description;
  }
  function allWeights() {
    const selected = weight.valueAsNumber+3;
    const bands = [[6],[1,6,12],[1,6,10,15],[1,6,12,17,23]];
    const heights = [14,44,84,107,84,44,14];
    const stream = group(0,182,'jade');
    // Two bundles of curves join the seven weight columns.
    for(let i=-10;i<=10;i++) {
      const y = heights.map(h=>h*i/10);
      let d='M0,0';
      centers.forEach((x,j)=>{
        const half=(x+(centers[j-1]||0))/2;
        d+=' C'+half+','+(y[j-1]||0)+' '+half+','+y[j]+' '+x+','+y[j];
      });
      line(stream,d+' Q648,0 660,0',.19,.9);
    }
    let index=0;
    centers.forEach((x,j)=>{
      const colour=j===selected?'ochre':'jade';
      const band=Math.min(j,6-j);
      const node=group(x,182,colour);
      const outer=[20,34,46,63][band];
      for(const sign of [-1,1]) line(node,'M0,'+sign*(outer+6)+' V'+sign*112,.35);
      const disk=circle(node,outer+4,.92,1.1);
      disk.setAttribute('fill','var(--bg-panel)');
      rose(node,outer,12,.18);
      if(j===selected) ticks(node,outer+7,12+band*12);
      bands[band].forEach((n,k)=>{
        const radius=band===0?outer:outer*k/(bands[band].length-1);
        if(radius) circle(node,radius,.42);
        ring(index,n,x,182,radius,band===0?5.5:5.2,colour,k*.22);
        index+=n;
      });
      text(node,0,-125,weights[j],'ink-number');
      text(node,0,139,['−3','−2','−1','0','+1','+2','+3'][j]);
    });
    text(layer,330,361,'Internal weight','ink-title');
    const [label,count,rank]=table[selected];
    const outcome=selected===3 ? 'Only eleven independent ordinary classes remain. Try the other weights.'
      : selected<3 ? 'All '+rank+' remain independent in ordinary cohomology.'
      : 'All '+count+' have zero ordinary class. Try the opposite weight.';
    find('#weight-value').value=label;
    weight.setAttribute('aria-valuetext','Weight '+label+', dimension '+count+', rank '+rank);
    caption('Seven weights, one pattern',
      'At weight '+label+' both the curve and the plane give '+count+' dimensions. On the plane, take ordinary classes. '+outcome,
      'Dimensions from weight minus three to plus three are 6, 19, 32, 59, 32, 19, 6. Weight '+label+' is gold.');
  }
  function strings() {
    let index=middle;
    for(const [centre,size,rows] of [[85,5,1],[219,4,4],[333,3,6],[428,2,4]]) {
      const node=group(centre,181,'jade');
      const span=(size-1)*13;
      text(node,0,-121,rows+' × '+size,'ink-title');
      for(let j=0;j<rows;j++){
        const y=36*(j-(rows-1)/2);
        line(node,'M'+(-span-9)+','+y+' h'+(2*span+18),.75,1.6);
        for(let k=0;k<size;k++) dot(index++,centre-span+26*k,y+181,7.7,'jade');
      }
    }
    line(layer,'M25,305 v9 H463 v-9 M486,27 V358',.35);
    text(layer,244,351,'47 in longer strings','ink-title jade');
    const singles=group(574,181,'ochre');
    text(singles,0,-121,'12 × 1','ink-title');
    rose(singles,63,12,.32);
    circle(singles,64);
    ring(single,12,574,181,64,8,'ochre');
    text(singles,0,170,'12 singlets','ink-title');
    caption('What do rotations see?',
      'Follow one row of linked dots. A rotation can mix the forms in that row. The longer rows account for 47 dimensions. The other twelve are singlets. Each is unchanged by every spatial rotation.',
      'One string of five, four of four, six of three, four of two and twelve strings of one give 59 dimensions.');
  }
  function ordinary() {
    const boundary=periods.checked;
    const left=group(161,183,'jade'), right=group(491,183,'ember');
    line(layer,'M323,26 V354',.28);
    rose(left,94,11,.24);
    circle(left,94);
    ring(single,11,161,183,94,10,'jade',0,boundary);
    text(left,0,12,'11','ink-number');
    text(left,0,-130,'Ordinary image','ink-title');
    text(left,0,166,boundary?'Set aside':'Visible','ink-title');
    text(right,0,-130,'Zero ordinary class','ink-title');
    for(const r of [62,87,112]) circle(right,r,boundary ? .72 : .36);
    for(let k=0;k<16;k++) line(right,'M'+position(k,16,56)+' L'+position(k,16,120),.24);
    if(boundary) rose(right,112,16,.24);
    for(let k=0;k<48;k++) {
      const [x,y]=position(k%16,16,62+25*Math.floor(k/16));
      dot(k===47?missing:middle+k,491+x,183+y,7.5,'ember',!boundary);
    }
    text(right,0,12,'48','ink-number');
    text(right,0,166,boundary?'Detected by periods':'Invisible','ink-title');
    caption(boundary?'A measurement at infinity':'What survives the map?',
      boundary ? 'Integrate against test forms on large spheres. These periods recover 48 independent coefficients. Among the forms they detect is one rotational singlet.'
        : 'Pass to ordinary cohomology. Eleven independent classes remain. The 48 open circles represent harmonic forms whose ordinary class is zero. Can we still detect them?',
      'The ordinary class map has rank 11 and kernel of dimension 48. '+(boundary?'Periods detect all 48.':'The kernel is shown with open circles.'));
  }
  function singlets() {
    const node=group(212,195,'jade');
    ticks(node,142,60);
    rose(node,118,12,.33);
    circle(node,118,.65,1.3);
    for(let k=1;k<12;k++) {
      const [x,y]=position(k,12,118,tau/4);
      dot(single+k-1,212+x,195+y,11,'jade');
    }
    text(node,0,11,'12','ink-number');
    const unit=group(330,195,'ochre');
    for (const r of [17,24,31]) circle(unit,r,.78-r/60,1.6);
    dot(missing,330,195,11,'ochre',true);
    line(unit,'M31,0 H94 L118,-50 H273',.88,1.6);
    line(node,'M60,102 L195,102 232,70 H390',.76,1.6);
    text(layer,524,98,'1 singlet line','ink-title ochre');
    text(layer,524,126,'zero class','ochre');
    text(layer,524,244,'11 dimensions','ink-title jade');
    text(layer,524,299,'ordinary image','jade');
    caption('The one missing singlet',
      'The 48 include all 47 dimensions in the longer strings. That leaves one dimension. A period detects this singlet line on the space of three points. Which line is it on the curve?',
      'Twelve spatial singlets. Eleven independent ordinary classes and one line in the kernel, marked with a gold ring.');
  }
  function scalarPlane() {
    const node=group(196,190,'jade');
    ticks(node,139,100);
    circle(node,135,.62);
    circle(node,106,.36);
    circle(node,67,.35);
    for(let k=0;k<24;k++) line(node,'M0,0 L'+position(k,24,135),.18);
    line(node,'M-151,0 H151 M0,-151 V151',.86,1.5);
    text(node,168,8,'A','ink-axis');
    text(node,0,-158,'B','ink-axis');
    needle=make(node,'g',{class:'ochre'});
    line(needle,'M-134,0 H134',1,3.5);
    for(const cx of [-134,134]) {
      make(needle,'circle',{cx,r:9,fill:'currentColor',stroke:'var(--bg-panel)','stroke-width':2});
      make(needle,'circle',{cx,r:15,opacity:.45});
    }
    make(needle,'circle',{r:5,fill:'var(--bg-panel)','stroke-width':2});
    dial=make(node,'circle',{class:'turnable',r:158,fill:'transparent',stroke:'none'});
    text(layer,514,83,'Candidate on the curve','ink-title');
    formula=text(layer,514,133,'','ink-title ochre');
    line(layer,'M402,167 H626',.4);
    text(layer,514,216,'Same weights','ink-title jade');
    text(layer,514,252,'Same symmetries','ink-title jade');
    text(layer,514,316,'One unknown line','ink-title ochre');
    caption('Two identical labels',
      'Of the twelve singlets on the curve, two are fixed by the symmetries of the handles. Call them A and B. Which combination corresponds to the missing line?', '');
    rotate();
    function turn(event) {
      const point=new DOMPoint(event.clientX,event.clientY).matrixTransform(dial.getScreenCTM().inverse());
      if (Math.hypot(point.x,point.y)<8) return;
      angle.value=Math.round((Math.atan2(-point.y,point.x)*360/tau+180)%180);
      rotate();
    }
    dial.addEventListener('pointerdown',event=>{
      if (!event.isPrimary || event.button!==0) return;
      dial.setPointerCapture(event.pointerId);
      turn(event);
    });
    for (const type of ['pointermove','pointerup']) dial.addEventListener(type,event=>{
      if (dial.hasPointerCapture(event.pointerId)) turn(event);
    });
  }
  function rotate() {
    const a=angle.valueAsNumber, theta=a*tau/360;
    needle.setAttribute('transform','rotate(' + (-a) + ')');
    const x=Math.cos(theta), y=Math.sin(theta);
    formula.textContent = a===0 || a===180 ? 'A' : a===90 ? 'B' :
      (x<0?'−':'')+Math.abs(x).toFixed(2)+' A + '+y.toFixed(2)+' B';
    find('#line-degrees').value=a+'°';
    const description='Candidate line at '+a+' degrees, spanned by '+formula.textContent+
      '. All symmetry labels stay unchanged.';
    angle.setAttribute('aria-valuetext',description);
    find('desc').textContent=description;
  }
  const scenes=[allWeights,strings,ordinary,singlets,scalarPlane];
  function show(i) {
    active=i;
    steps.forEach((el,j)=>el.setAttribute('aria-pressed',String(i===j)));
    back.disabled=i===0;
    next.textContent=['Find the 59 →','Ordinary classes →','Find the 12 →','Turn the line →','Start again ↺'][i];
    find('.form-filter').hidden=i!==2;
    find('.angle-tools').hidden=i!==4;
    find('.weight-tools').hidden=i!==0;
    svg.classList.toggle('pick-weight',i===0);
    svg.classList.toggle('turn-line',i===4);
    // Collapse the outer weights towards their respective sides.
    dots.forEach((el,k)=>{
      const showAll=i===0, central=i<3 && k>=middle && k<=missing;
      if (showAll || central || (i===3 && k>=single && k<=missing)) return;
      el.style.opacity=0;
      el.setAttribute('r','0');
      el.style.transform='translate('+(k<middle?-8:668)+'px,190px)';
    });
    ink.replaceChildren();
    layer=make(ink,'g',{});
    scenes[i]();
  }
  steps.forEach((button,i)=>button.addEventListener('click',()=>show(i)));
  back.addEventListener('click',()=>show(active-1));
  next.addEventListener('click',()=>{
    if (active===steps.length-1) {
      periods.checked=false;
      angle.value=angle.defaultValue;
      weight.value=weight.defaultValue;
    }
    show((active+1)%steps.length);
  });
  function selectWeight() {
    layer.replaceChildren();
    allWeights();
  }
  weight.addEventListener('input',selectWeight);
  svg.addEventListener('click',event=>{
    if (active!==0) return;
    const {x}=new DOMPoint(event.clientX,event.clientY).matrixTransform(svg.getScreenCTM().inverse());
    const closest=centers.reduce((a,b)=>Math.abs(a-x)<Math.abs(b-x)?a:b);
    weight.value=centers.indexOf(closest)-3;
    selectWeight();
  });
  periods.addEventListener('change',()=>show(2));
  angle.addEventListener('input',rotate);
  show(0);
  plate.hidden=false;
})();
