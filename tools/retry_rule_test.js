const fs=require('fs');require(require('path').join(__dirname,'..','js','retry.js'));
const pool=JSON.parse(fs.readFileSync('data/books/math-practice/t7.json'))['7-2'].questions;
const L=['easy','medium','hard'];const lv=q=>L.indexOf(q.difficulty);
let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
function child(name,p,learn){ // p[level] chance right; learn = gain per round
  let first=pool.slice().sort(()=>rnd()-.5).slice(0,10), state={}, qs=first, out=[];
  for(let r=0;r<7&&qs.length;r++){
    const pr=p.map(x=>Math.min(.97,x+learn*r));
    const ans=qs.map(q=>({questionId:q.id,isCorrect:rnd()<pr[lv(q)]}));
    const pct=Math.round(ans.filter(a=>a.isCorrect).length/ans.length*100);
    const res=FastRetry.plan(pool,ans,state,rnd);
    out.push(pct+'%('+qs.map(q=>q.difficulty[0]).join('')+')'+(res.eased?'*':''));
    // checks
    const ids=new Set(ans.map(a=>a.questionId));
    if(res.qs.some(q=>ids.has(q.id)))console.log('REPEAT BUG');
    if(res.qs.length&&res.qs.length<5)console.log('SHORT BUG',res.qs.length);
    if(new Set(res.qs.map(q=>q.id)).size!==res.qs.length)console.log('DUP BUG');
    state=res.state;qs=res.qs;
  }
  console.log(name.padEnd(9),out.join(' '));
}
child('strong',[.95,.85,.7],.05);child('average',[.85,.65,.4],.08);child('weak',[.7,.4,.2],.08);child('stuck',[.5,.2,.05],.0);child('fastlearn',[.6,.4,.2],.2);
// controls (each round padded with right answers so the round is not "low", except where stated)
const h=pool.find(q=>q.difficulty==='hard'),k=FastRetry.kind(h);
const pad=(skip)=>pool.filter(q=>FastRetry.kind(q)!==k&&!skip.includes(q.id)).slice(0,3).map(q=>({questionId:q.id,isCorrect:true}));
let a=FastRetry.plan(pool,[{questionId:h.id,isCorrect:false},...pad([])],{},rnd);
console.log('1 miss, round ok -> stays hard:',a.state[k].level===2,'eased',a.eased);
let low=FastRetry.plan(pool,[{questionId:h.id,isCorrect:false}],{},rnd);
console.log('1 miss, round under 50 -> drops now:',low.state[k].level===1,'eased',low.eased);
const q2=a.qs.find(q=>a.state[FastRetry.kind(q)]&&a.state[FastRetry.kind(q)].streak===1),k2=FastRetry.kind(q2);
let b=FastRetry.plan(pool,[{questionId:q2.id,isCorrect:false},...pad([q2.id])],a.state,rnd);
console.log('2nd miss -> one level easier:',b.state[k2].level===1,'eased',b.eased);
const q3=b.qs.find(q=>{const s=b.state[FastRetry.kind(q)];return s&&s.level<s.target;}),k3=FastRetry.kind(q3);
let c=FastRetry.plan(pool,[{questionId:q3.id,isCorrect:true},...pad([q3.id])],b.state,rnd);
console.log('right at easier level -> back up, asked again:',c.state[k3]&&c.state[k3].level===2,c.qs.length>0);
const q4=c.qs.find(q=>c.state[FastRetry.kind(q)]),k4=FastRetry.kind(q4);
let d=FastRetry.plan(pool,[{questionId:q4.id,isCorrect:true}],c.state,rnd);
console.log('right at original level -> kind done:',!d.state[k4]);
console.log('all right, nothing pending -> no round:',FastRetry.plan(pool,[{questionId:h.id,isCorrect:true}],{},rnd).qs.length===0);
