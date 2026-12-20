// Exercise the quiz's actual inline script with a minimal DOM and storage.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('reference-quiz-v5.html','utf8');
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
class Element {
 constructor(tag='div'){this.tag=tag;this.children=[];this.style={};this.checked=false;this.value='';this.name='';this.textContent=''}
 append(...a){this.children.push(...a)}
 after(...a){this.siblings=(this.siblings||[]).concat(a)}
 get elements(){return this.walk().filter(e=>e.tag==='input')}
 walk(){return this.children.flatMap(e=>[e,...e.walk()])}
 querySelectorAll(s){return this.walk().filter(e=>e.tag==='input'&&(!s.includes(':checked')||e.checked))}
 scrollIntoView(){}
}
async function test(n,mode){
 const bank=JSON.parse(fs.readFileSync('banks/reference-'+n+'.json'));
 const ids=Object.fromEntries('title status source last quiz nav prev next all grade retry score counter bar'.split(' ').map(id=>[id,new Element()]));
 const storage=new Map();
 const ctx={document:{getElementById:id=>ids[id]||ids.quiz.walk().find(e=>e.id===id),createElement:t=>new Element(t),createTextNode:t=>Object.assign(new Element('text'),{textContent:t})},location:{search:'?ref='+n,reload(){}},URLSearchParams,localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v),removeItem:k=>storage.delete(k)},fetch:async()=>({ok:true,json:async()=>bank}),Math,Date};
 vm.runInNewContext(script,ctx);await new Promise(resolve=>setImmediate(resolve));
 assert.equal(ids.quiz.children.length,bank.questions.length);
 ids.next.onclick();assert.equal(ids.prev.disabled,false);ids.prev.onclick();ids.all.onclick();
 for(const q of bank.questions){let input=ids.quiz.elements.find(e=>e.name===q.id&&Number(e.value)===(mode==='zero'?q.options.findIndex(o=>o!==q.answer):q.options.indexOf(q.answer)));if(mode==='full'||mode==='zero'||mode==='partial'&&Number(q.id.split('-')[1])<=7)input.checked=true}
 ids.quiz.onchange();assert.ok(storage.has('sqq-reference-'+n+'-draft'));
 ids.grade.onclick();const expected=mode==='full'?bank.questions.length:mode==='partial'?7:0;
 assert.equal(JSON.parse(storage.get('sqq-reference-'+n)).score,expected);
 assert.equal(storage.has('sqq-reference-'+n+'-draft'),false);
 assert.ok(ids.quiz.elements.every(e=>e.disabled));
 console.log(n,mode,expected+'/'+bank.questions.length);
}
(async()=>{for(const n of JSON.parse(fs.readFileSync('banks/catalog.json')).banks)for(const mode of ['full','zero','partial','empty'])await test(n,mode)})().catch(e=>{console.error(e);process.exit(1)});
