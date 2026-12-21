(function(root){'use strict';
function rng(seed){return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}}
function mix(a,r){a=[...a];for(let i=a.length-1;i>0;i--){let j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
function build(banks,model){
 if(!Number.isInteger(model)||model<1||model>5)throw Error('نموذج غير صالح');
 let r=rng(402026+model*7919),used=new Set(),out=[];
 // Known overlaps retained in the source banks are excluded from a single model.
 const conflicts=[['R6-16','R6-40'],['R25-30','R25-39'],['R23-44','R23-67'],['R17-5','R22-53'],['R20-1','R23-3']];
 const blocked=id=>conflicts.some(([a,b])=>(id===a&&used.has(b))||(id===b&&used.has(a)));
 const take=b=>{let q=mix(b.questions,r).find(q=>!used.has(q.id)&&!used.has(q.question.trim())&&!blocked(q.id));if(!q)return false;used.add(q.id);used.add(q.question.trim());out.push({...q,ref:b.reference,refTitle:b.title,options:mix(q.options,r)});return true};
 let order=mix(banks,r);for(let b of order)if(!take(b))throw Error('بنك غير كاف');
 while(out.length<40){let added=false;for(let b of mix(banks,r)){if(out.length===40)break;if(take(b))added=true}if(!added)throw Error('أسئلة غير كافية')}
 return mix(out,r)
}
const api={build,mix,rng};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.Selection=api;
})(typeof globalThis!=='undefined'?globalThis:this);
