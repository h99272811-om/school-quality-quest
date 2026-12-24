(async()=>{
 const n=new URLSearchParams(location.search).get('ref');
 if(!['6','10','11','13','20','23','25','28','29','31','32','34'].includes(n))return;
 try{
  const r=await fetch('assets/regulatory-review.json');if(!r.ok)return;
  const data=await r.json(),entry=data.references[n];if(!entry)return;
  const box=document.createElement('aside');box.className='regulatory-note';box.setAttribute('aria-label','ملاحظة التوثيق');
  const p=document.createElement('p');p.textContent=entry.note;box.append(p);
  for(const key of entry.sources){const s=data.sources[key],a=document.createElement('a');a.href=s.url;a.target='_blank';a.rel='noopener';a.textContent=s.title;box.append(a,document.createTextNode(' '))}
  const anchor=document.getElementById('status')||document.getElementById('detail');if(anchor)anchor.after(box);
 }catch(e){}
})();
