const assert=require('node:assert/strict'),fs=require('node:fs');
const {build}=require('../assets/selection.js'),catalog=require('../banks/catalog.json');
const banks=catalog.banks.map(n=>JSON.parse(fs.readFileSync('banks/reference-'+n+'.json','utf8')));
const ids=new Set(),texts=new Set();
for(const b of banks)for(const q of b.questions){
 assert(!ids.has(q.id),q.id);ids.add(q.id);
 assert.equal(q.options.length,4,q.id);assert.equal(new Set(q.options).size,4,q.id);
 assert(q.options.includes(q.answer)&&q.explanation&&q.page>0,q.id);
}
for(let m=1;m<=5;m++){
 const qs=build(banks,m);assert.equal(qs.length,40);assert.equal(new Set(qs.map(q=>q.id)).size,40);
 assert.equal(new Set(qs.map(q=>q.ref)).size,banks.length);
 assert.deepEqual(qs,build(banks,m));assert(qs.every(q=>q.options.includes(q.answer)));
 console.log('Model',m,'40 questions,',banks.length,'references');
}
console.log(ids.size,'reference records validated');
