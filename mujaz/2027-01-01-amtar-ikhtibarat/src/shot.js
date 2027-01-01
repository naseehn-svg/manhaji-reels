const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+path.resolve('index.html'));await p.evaluate(()=>document.fonts.ready);
const mode=process.argv[2];
if(mode==='test'){for(const t of process.argv.slice(3)){await p.evaluate(t=>render(t),+t);await p.screenshot({path:`t_${t}.png`})}}
else{const T=await p.evaluate(()=>TOTAL);const n=Math.round(T*30);console.log('TOTAL',T,n);
 for(let i=0;i<n;i++){await p.evaluate(t=>render(t),i/30);await p.screenshot({path:`frames/f${String(i).padStart(5,'0')}.jpg`,quality:93,type:'jpeg'})}}
await b.close()})();
