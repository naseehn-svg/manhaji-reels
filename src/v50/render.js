// usage: node render.js stills | node render.js frames <worker> <nworkers>
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const TL=JSON.parse(fs.readFileSync('timeline.json','utf8')); const FPS=30;
(async()=>{
  const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  await p.addInitScript(tl=>{window.TL=tl},TL);
  await p.goto('file://'+path.resolve('video.html')); await p.evaluate(()=>document.fonts.ready);
  const mode=process.argv[2];
  if(mode==='stills'){
    fs.mkdirSync('stills',{recursive:true});
    for(const s of TL.scenes){ await p.evaluate(t=>seek(t),s.end-0.3); await p.screenshot({path:`stills/${s.id}.jpg`,type:'jpeg',quality:80}); }
  } else {
    const w=+process.argv[3],n=+process.argv[4],N=Math.ceil(TL.total*FPS); fs.mkdirSync('frames',{recursive:true});
    const a=Math.floor(N*w/n),z=Math.floor(N*(w+1)/n);
    for(let f=a;f<z;f++){ await p.evaluate(t=>seek(t),f/FPS); await p.screenshot({path:`frames/${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:93}); }
  }
  await b.close();
})();
