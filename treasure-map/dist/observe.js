'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const W = 52205, H = 31171, SCALE = 5760 / W, SOURCE_FLOOR = 2 * SCALE;
  const stages = [
    {name:'Naked eye',kicker:'01 / UNAIDED EYE',resolution:60,description:'The LMC is a diffuse cloud under dark skies. At this scale, most of its stars merge into a glow. The marked rectangle is only the Roman field, not the entire galaxy.'},
    {name:'10× binoculars',kicker:'02 / A CLOSER LOOK',resolution:6,description:'Magnification makes broad structure easier to distinguish. The LMC’s bar becomes more apparent, while dense groups of stars still blend together. This is an idealized resolution scale.'},
    {name:'Backyard telescope',kicker:'03 / THROUGH THE EYEPIECE',resolution:2,description:'Finer structure starts to separate. Clusters and nebulae can take on distinct shapes, although what you actually detect depends on aperture, sky, and magnification. Here we assume 2″ seeing.'},
    {name:'Big ground telescope',kicker:'04 / A CAMERA UNDER GOOD SKIES',resolution:.8,description:'A large telescope gathers far more light. In this 0.8″ seeing example, atmospheric blur still limits detail. Adaptive optics can sharpen selected fields beyond this milestone.'},
    {name:'Roman image',kicker:'05 / YOUR ORIGINAL IMAGE',resolution:SOURCE_FLOOR,description:'Now the local TIFF cutout supplies its full detail. Dense stellar fields break into points. This is the processed Roman release, with its original exposure depth and assigned colors.'},
    {name:'Hubble reference',kicker:'06 / BEYOND THIS SOURCE',resolution:.05,description:'Hubble can resolve about 0.05″ in visible light. That would require a different observation. This view stays at the Roman source limit: moving farther does not create new stars or finer structure.'}
  ];
  const targets = {
    'snow-globe': {x:30331,y:22921,size:2000,title:'NGC 1916',note:'Watch a smooth concentration become a field of separate points. This tests blending, not which stars your eye could detect.'},
    'background': {x:15635,y:20311,size:2300,title:'Background galaxy pair',note:'Watch the extended galaxy shapes emerge among the foreground points. Their actual visibility requires brightness and exposure information.'},
    's-nebula': {x:35760,y:22190,size:6200,title:'The S-shaped nebula',note:'Follow the curved gas structure as finer detail returns. Roman’s violet color is an assigned color, not a prediction of an eyepiece view.'}
  };
  const canvas = $('sky'), ctx = canvas.getContext('2d');
  const cache = new Map();
  let overview, crop, targetId='snow-globe', value=0, mode='sky', original=false, frame=0, loadSerial=0;
  let viewW=1, viewH=1, preparedKey='', prepared=null, preparedOverview=null, renderCount=0;
  let seed=75421;
  function rand(){seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;}
  const stars=Array.from({length:320},()=>({x:rand(),y:rand()*.84,r:.35+rand()*.95,a:.15+rand()*.7}));
  const ridge=Array.from({length:33},(_,i)=>({x:i/32,y:.84+Math.sin(i*.6)*.025+rand()*.04}));
  function loadImage(src){if(cache.has(src))return cache.get(src);const promise=new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>resolve(im);im.onerror=()=>reject(new Error('Image unavailable: '+src));im.src=src;});cache.set(src,promise);return promise;}
  function interpolate(a,b,t){return a+(b-a)*t;}
  function logInterpolate(a,b,t){return Math.exp(interpolate(Math.log(a),Math.log(b),t));}
  function stagePosition(){const x=value/100,lo=Math.min(4,Math.floor(x));return {x,lo,t:x-lo};}
  function resolution(){const {lo,t}=stagePosition();return logInterpolate(stages[lo].resolution,stages[lo+1].resolution,t);}
  function formatAngle(a){return a>=3600?(a/3600).toFixed(a>=36000?0:1)+'°':a>=60?(a/60).toFixed(1)+'′':a.toFixed(a<1?2:1)+'″';}
  function getFraming(){
    const target=targets[targetId];
    // Presentation framing, intentionally not claimed as a telescope's field of view.
    const close=Math.max(target.size*SCALE*1.35,target.size*SCALE*viewW/viewH*1.35);
    const widths=[72000,21600,Math.max(3600,close*2.5),Math.max(950,close*1.4),close,close];
    const {lo,t,x}=stagePosition();
    return {width:mode==='detail'?close:logInterpolate(widths[lo],widths[lo+1],t),cx:mode==='detail'?target.x:interpolate(W/2,target.x,Math.min(1,x/2)),cy:mode==='detail'?target.y:interpolate(H/2,target.y,Math.min(1,x/2))};
  }
  function prepare(im,pixelScale,desired,gray){
    const floor=2*pixelScale;
    const sigma=Math.sqrt(Math.max(0,desired*desired-floor*floor))/2.355/pixelScale;
    // Reduce the working image before large convolutions, keeping blur radius bounded.
    const shrink=Math.max(1,sigma/6,im.naturalWidth/Math.max(2048,viewW*2));
    const a=document.createElement('canvas');a.width=Math.max(2,Math.round(im.naturalWidth/shrink));a.height=Math.max(2,Math.round(im.naturalHeight/shrink));
    const ac=a.getContext('2d');ac.imageSmoothingQuality='high';ac.drawImage(im,0,0,a.width,a.height);
    const b=document.createElement('canvas');b.width=a.width;b.height=a.height;
    const bc=b.getContext('2d');bc.filter=`blur(${sigma/shrink}px) grayscale(${gray})`;bc.drawImage(a,0,0);bc.filter='none';
    return b;
  }
  function queue(){if(!frame)frame=requestAnimationFrame(draw);}
  function draw(){
    frame=0;renderCount++;
    const dpr=Math.min(window.devicePixelRatio||1,2);
    const rect=canvas.getBoundingClientRect();viewW=rect.width;viewH=rect.height;
    if(canvas.width!==Math.round(viewW*dpr)||canvas.height!==Math.round(viewH*dpr)){canvas.width=Math.round(viewW*dpr);canvas.height=Math.round(viewH*dpr);}
    ctx.setTransform(1,0,0,1,0,0);
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.setTransform(dpr,0,0,dpr,0,0);
    const {x}=stagePosition(), skyAmount=mode==='sky'?Math.max(0,1-x/2):0;
    ctx.fillStyle='#02040a';ctx.fillRect(0,0,viewW,viewH);
    if(skyAmount>0){
      ctx.globalAlpha=skyAmount;
      const gradient=ctx.createLinearGradient(0,0,0,viewH);gradient.addColorStop(0,'#040b1b');gradient.addColorStop(.65,'#102139');gradient.addColorStop(1,'#293449');ctx.fillStyle=gradient;ctx.fillRect(0,0,viewW,viewH);
      stars.forEach(s=>{ctx.globalAlpha=skyAmount*s.a;ctx.beginPath();ctx.arc(s.x*viewW,s.y*viewH,s.r,0,Math.PI*2);ctx.fillStyle='#d2e1f2';ctx.fill();});ctx.globalAlpha=1;
    }
    const f=getFraming(), px=viewW/f.width*SCALE;
    const centerX=viewW/2,centerY=viewH*(mode==='sky'?.46:.48);
    const toX=n=>centerX+(n-f.cx)*px,toY=n=>centerY+(n-f.cy)*px;
    const gray=$('color').checked?1-Math.max(0,Math.min(1,x-2)):1;
    const desired=original?SOURCE_FLOOR:Math.max(SOURCE_FLOOR,resolution());
    const actualGray=original?0:gray;
    const key=[targetId,desired.toFixed(5),actualGray.toFixed(3),original].join(':');
    if(overview&&crop&&key!==preparedKey){
      preparedOverview=prepare(overview,W/overview.naturalWidth*SCALE,desired,actualGray);
      prepared=prepare(crop,SCALE,desired,actualGray);preparedKey=key;
    }
    if(preparedOverview&&prepared){
      ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
      // The synthetic sky is not a photometric model. Use the image as a glowing patch.
      ctx.globalCompositeOperation=skyAmount>.01?'screen':'source-over';
      if(mode==='sky'){
        ctx.globalAlpha=Math.max(0,Math.min(1,3-x));
        ctx.drawImage(preparedOverview,toX(0),toY(0),W*px,H*px);
        ctx.globalAlpha=1;
      }
      const target=targets[targetId],left=target.x-target.size/2,top=target.y-target.size/2;
      // In the detail area the crop replaces the overview, preserving matching framing.
      if(mode==='detail'||x>=1.5){ctx.globalCompositeOperation='source-over';ctx.drawImage(prepared,toX(left),toY(top),target.size*px,target.size*px);}
      ctx.globalCompositeOperation='source-over';
      if(mode==='detail'||x>=3){
        ctx.strokeStyle='#8798b544';ctx.lineWidth=1;ctx.strokeRect(toX(left),toY(top),target.size*px,target.size*px);
        ctx.fillStyle='#aab9cc';ctx.font='9px system-ui';ctx.textAlign='center';ctx.fillText('LOCAL TIFF CUTOUT',centerX,Math.max(85,toY(top)-12));
      }
      if(mode==='sky'&&x<2){
        const bx=toX(0),by=toY(0),bw=W*px,bh=H*px;
        ctx.strokeStyle='#e7c38599';ctx.lineWidth=1;ctx.setLineDash([3,4]);ctx.strokeRect(bx,by,bw,bh);ctx.setLineDash([]);
        ctx.fillStyle='#ead3b0';ctx.font='11px system-ui';ctx.textAlign='center';ctx.fillText('Roman field · 1.6° wide',centerX,Math.min(viewH-125,Math.max(112,by-12)));
        if(x<.8){const r=1800/f.width*viewW/2,mx=viewW*.79,my=viewH*.3;ctx.strokeStyle='#b3becd';ctx.beginPath();ctx.arc(mx,my,r,0,Math.PI*2);ctx.stroke();ctx.font='10px system-ui';ctx.fillStyle='#aab9cc';ctx.fillText('Full Moon size',mx,my+r+17);}
      }
    }
    if(skyAmount>0){
      ctx.globalAlpha=skyAmount;ctx.beginPath();ctx.moveTo(0,viewH);ridge.forEach(p=>ctx.lineTo(p.x*viewW,p.y*viewH));ctx.lineTo(viewW,viewH);ctx.closePath();ctx.fillStyle='#03070c';ctx.fill();ctx.globalAlpha=1;
    }
    const scaleAngle=f.width/5,barWidth=viewW/5;
    ctx.fillStyle='#cad4df';ctx.strokeStyle='#aab6c6';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(24,viewH-120);ctx.lineTo(24+barWidth,viewH-120);ctx.moveTo(24,viewH-124);ctx.lineTo(24,viewH-116);ctx.moveTo(24+barWidth,viewH-124);ctx.lineTo(24+barWidth,viewH-116);ctx.stroke();ctx.font='10px system-ui';ctx.textAlign='left';ctx.fillText(formatAngle(scaleAngle),24,viewH-130);
    $('scene-title').textContent=original?'Original Roman image · same framing':mode==='detail'?targets[targetId].title+' · digitally enlarged':x<1?'A small patch in a big sky':targets[targetId].title+' · moving closer';
    $('scene-note').textContent=mode==='detail'?'Fixed framing · '+formatAngle(f.width)+' across · not naked-eye apparent size':x<2?'Synthetic sky · '+formatAngle(f.width)+' across · only the marked field is imaged':'Image view · '+formatAngle(f.width)+' across · illustrative framing';
    $('scene-label').textContent=mode==='detail'?'SAME PATCH · SAME FRAMING':x<2?'ILLUSTRATIVE NIGHT SKY':'YOUR LOCAL TIFF CUTOUT';
    // Small read-only diagnostic for browser verification; no external service.
    window.observingState={ready:!!crop&&!!overview,target:targetId,value,mode,original,requestedArcsec:resolution(),appliedArcsec:desired,fieldArcsec:f.width,renderCount};
  }
  function update(){
    const nearest=Math.round(value/100),stage=stages[nearest];
    $('stage-title').textContent=stage.name;$('stage-kicker').textContent=stage.kicker;$('stage-description').textContent=stage.description;
    const r=resolution();$('resolution').textContent=value>=400?'Source limit':formatAngle(r);
    $('resolution-label').textContent=value>400?'Image detail remains unchanged':'Illustrative angular detail';
    $('resolution-note').textContent=value>400?'Hubble reference: 0.05″ · source sampling: ~0.11″/px':value===400?'~0.11″ / pixel; not a measured resolution.':'Smaller angles mean finer detail.';
    $('source-limit').hidden=value<=400;
    $('slider-value').textContent=value%100===0?stage.name:'Between '+stages[Math.floor(value/100)].name+' and '+stages[Math.ceil(value/100)].name;
    $('instrument').setAttribute('aria-valuetext',$('slider-value').textContent);
    document.querySelectorAll('[data-stage]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.stage)===nearest)));
    $('sky-mode').setAttribute('aria-pressed',String(mode==='sky'));$('detail-mode').setAttribute('aria-pressed',String(mode==='detail'));
    $('original').setAttribute('aria-pressed',String(original));$('original').textContent=original?'Return to simulation':'Compare original';
    $('target-note').textContent=targets[targetId].note;queue();
  }
  async function loadTarget(){
    const serial=++loadSerial;$('loading').hidden=false;$('loading').textContent='Opening your local image…';crop=null;prepared=null;preparedOverview=null;preparedKey='';
    try{
      const im=await loadImage('assets/observing/'+targetId+'.jpg');
      if(serial!==loadSerial)return;crop=im;$('loading').hidden=true;update();
    }catch(e){if(serial===loadSerial){$('loading').hidden=false;$('loading').textContent='This local image could not load. Reload to retry.';}console.error(e);}
  }
  $('instrument').addEventListener('input',()=>{value=Number($('instrument').value);original=false;update();});
  document.querySelectorAll('[data-stage]').forEach(b=>b.addEventListener('click',()=>{$('instrument').value=Number(b.dataset.stage)*100;$('instrument').dispatchEvent(new Event('input'));}));
  $('sky-mode').onclick=()=>{mode='sky';update();};$('detail-mode').onclick=()=>{mode='detail';update();};
  $('color').onchange=update;$('original').onclick=()=>{original=!original;update();};
  $('target').onchange=()=>{targetId=$('target').value;loadTarget();update();};
  $('method-open').onclick=$('sources-open').onclick=()=>$('method').showModal();$('method-close').onclick=()=>$('method').close();
  new ResizeObserver(queue).observe(canvas);
  loadImage('assets/overview.jpg').then(im=>{overview=im;return loadTarget();}).catch(e=>{$('loading').textContent='The local overview could not load. Reload to retry.';console.error(e);});
  update();
})();
