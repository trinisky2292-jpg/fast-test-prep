const fs=require('fs'),path=require('path'),ml=require('../js/mathlines.js');
const dir=path.join(__dirname,'../data/books/math-practice');
const qs=[];const walk=o=>{if(Array.isArray(o))o.forEach(walk);else if(o&&typeof o==='object'){if(o.question&&o.choices)qs.push(o);else Object.values(o).forEach(walk);}};
for(const f of fs.readdirSync(dir))walk(JSON.parse(fs.readFileSync(path.join(dir,f),'utf8')));
let none=0,lines=0,bad=[];
for(const q of qs){const L=ml(q.steps);if(!L.length)none++;lines+=L.length;
  for(const l of L){ // each line must appear word for word in a step, bounded by a non-number character
    const ok=q.steps.some(s=>{const i=s.indexOf(l);if(i<0)return false;const b=s[i-1]||' ',a=s[i+l.length]||' ';return !/[\d.]/.test(b)||b==='.'&&!/\d/.test(s[i-2]||'') ? !(/\d/.test(a)||a==='.'&&/\d/.test(s[i+l.length+1]||'')) : false;});
    if(!ok)bad.push(q.id+' | '+l);}}
console.log(qs.length,'questions;',none,'with no math line;',lines,'lines;',bad.length,'cut in the middle of a number');
bad.slice(0,12).forEach(x=>console.log('  BAD',x));
let seed=7;const rnd=()=>(seed=(seed*1103515245+12345)%2147483648)/2147483648;
for(let i=0;i<28;i++){const q=qs[Math.floor(rnd()*qs.length)];console.log(q.id,'|',q.question.slice(0,70),'\n    ',JSON.stringify(ml(q.steps)));}
