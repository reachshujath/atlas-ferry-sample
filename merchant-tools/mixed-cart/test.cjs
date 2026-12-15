'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const html=fs.readFileSync(__dirname+'/index.html','utf8');
class Element{
  constructor(){this.children=[];this.dataset={};this.value=''}
  append(x){this.children.push(x);return x}
  insertRow(){return this.append(new Element())}
  insertCell(){return this.append(new Element())}
  replaceChildren(){this.children=[]}
  setAttribute(k,v){this[k]=v}
}
const ids=Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],new Element()]));
ids.base.value=html.match(/id="base".*?value="([^"]*)"/)[1];
ids.rates.value=html.match(/<textarea[^>]*>([^<]*)/)[1];
let printed=false;
const ctx={document:{getElementById:x=>ids[x],createElement:()=>new Element()},window:{print:()=>printed=true}};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],ctx);
const {plan,match,money}=ctx;
assert.equal(ids.rows.children.length,7);
assert.match(ids.summary.textContent,/Books \+ Posters/);
function observe(i,v,result){
  const row=ids.rows.children[i].children,field=row[4].children[0];
  field.value=v;field.oninput();assert.equal(row[5].textContent,result);
}
observe(0,'5','Both');observe(3,'10','Per class');observe(4,'5','Per order');
assert.match(ids.status.textContent,/Mixed evidence/);
observe(3,'7.01','Neither');observe(4,'1.111','Invalid');observe(4,'','Untested');
ids.paper.onclick();assert(printed);
ids.base.value='';ids.base.oninput();assert.equal(ids.rows.children.length,0);assert(ids.output.hidden&&ids.paper.disabled);
ids.build.onclick();assert(ids.error.textContent);
ids.base.value='0';ids.rates.value='a = 0\nb = 3';ids.build.onclick();assert.match(ids.summary.textContent,/No basket/);
const bad=['','-1','1e4','1.234','10000000','0,1','$1','2 * [qty]','NaN','1.'];
for(const v of bad){assert.throws(()=>plan(v,'a=0\nb=2'));assert.throws(()=>plan('0','a=2\nb='+v))}
for(const v of ['a=1','a=1\n A=2','a=1\n=2','a=1\nb+z=3','a=1\nb=3=2','x'.repeat(33)+'=2\nb=4',Array.from({length:11},(_,i)=>i+'=1').join('\n')])assert.throws(()=>plan('0',v));
let cases=0;
for(let k=0;k<450;k++){
  const n=2+k%9,base=k%23,fees=Array.from({length:n},(_,i)=>(k*23+i*57)%101);
  const p=plan(String(base/100),fees.map((f,i)=>i+' = '+f/100).join('\r\n'));
  assert.equal(p.rows.length,n+n*(n-1)/2+Number(n>2));
  assert.equal(new Set(p.rows.map(r=>r.name)).size,p.rows.length);
  assert.equal(p.best.gap,[...fees].sort((a,b)=>b-a)[1]);
  for(const r of p.rows){
    const sorted=r.name.split(' + ').map(i=>fees[i]).sort((a,b)=>b-a);
    const high=base+sorted.shift(),gap=sorted.reduce((a,b)=>a+b,0);
    assert.equal(r.high,high);assert.equal(r.gap,gap);assert.equal(r.sum,high+gap);
    assert.equal(match(r,money(high)),gap?'Per order':'Both');
    assert.equal(match(r,money(high+gap)),gap?'Per class':'Both');cases++;
  }
}
const max=plan('9999999.99',Array.from({length:10},(_,i)=>i+'=9999999.99').join('\n')).rows.at(-1);
assert.equal(match(max,'109999999.89'),'Per class');
console.log('PASS',cases,'basket comparisons, 27 invalid setups, maximum total and simulated controls');
