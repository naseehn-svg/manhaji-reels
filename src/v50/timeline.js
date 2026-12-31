// usage: node timeline.js <audioDir> <ext>  -> timeline.json
const fs=require('fs'),{execSync}=require('child_process');
const [dir,ext]=process.argv.slice(2);
const sc=JSON.parse(fs.readFileSync('scenes.json','utf8'));
const LEAD=0.35,TAIL=0.55; let t=0; const out=[];
for(const s of sc){
  const a=+execSync(`ffprobe -v error -show_entries format=duration -of csv=p=0 ${dir}/${s.id}.${ext}`).toString();
  const clean=s.text.replace(/\|/g,''); const cues=[0]; let n=0;
  for(const part of s.text.split('|').slice(0,-1)){ n+=part.length; cues.push(LEAD+a*n/clean.length-0.25); }
  const dur=LEAD+a+TAIL; out.push({id:s.id,start:t,dur,end:t+dur,audio:a,cues}); t+=dur;
}
fs.writeFileSync('timeline.json',JSON.stringify({total:t,lead:LEAD,scenes:out}));
console.log('total',t.toFixed(1));
