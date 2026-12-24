const $=id=>document.getElementById(id);
const make=(tag,t,cls)=>{let e=document.createElement(tag);if(t!==undefined)e.textContent=t;if(cls)e.className=cls;return e};
const link=(t,url,cls='btn alt')=>{let a=make('a',t,cls);a.href=url;return a};
const icon=p=>{let s=document.createElementNS('http://www.w3.org/2000/svg','svg');s.setAttribute('viewBox','0 0 24 24');s.setAttribute('fill','none');s.setAttribute('stroke','currentColor');s.setAttribute('stroke-width','1.6');s.setAttribute('stroke-linecap','round');s.setAttribute('stroke-linejoin','round');let pth=document.createElementNS(s.namespaceURI,'path');pth.setAttribute('d',p);s.append(pth);return s};
async function loadLibrary(){let r=await fetch('assets/library.json?v=20261224e9');if(!r.ok)throw Error('تعذر تحميل المكتبة');return r.json()}
async function bank(n){let r=await fetch('banks/reference-'+n+'.json');if(!r.ok)throw Error('تعذر تحميل البنك');return r.json()}
function card(r,b){let c=make('article',undefined,'card doc');c.append(make('small','مرجع '+r.n),make('h3',r.name));c.append(make('span',b?b.questions.length+' سؤالًا':'تعذر تحميل البنك','pill'));if(b)c.append(make('small',b.status==='complete'?'مكتمل وفق سجل المرجع':'تغطية جزئية'));try{let v=JSON.parse(localStorage.getItem('sqq-reference-'+r.n));if(v)c.append(make('small','آخر نتيجة '+v.score+' / '+v.total))}catch(e){}let a=make('div',undefined,'actions');a.append(link('تفاصيل المرجع','reference.html?ref='+r.n,'btn'));if(b?.questions?.length)a.append(link('الاختبار','reference-quiz-v5.html?ref='+r.n));c.append(a);return c}
function registerApp(){
 if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).then(r=>r.update()).catch(()=>{});
 let promptEvent=null,btn=$('install'),help=$('installhelp');
 window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();promptEvent=e});
 let isInstalled=false;
 const installed=()=>{isInstalled=true;if(help)help.textContent=''};
 if(window.matchMedia('(display-mode: standalone)').matches||navigator.standalone)installed();
 window.addEventListener('appinstalled',installed);
 if(btn)btn.onclick=async()=>{
  if(isInstalled){if(help)help.textContent='التطبيق مثبت على هذا الجهاز.';return}
  if(promptEvent){try{await promptEvent.prompt();await promptEvent.userChoice}catch(e){if(help)help.textContent='يمكنك تثبيت التطبيق من قائمة المتصفح.'}promptEvent=null}
  else if(help)help.textContent=/iPhone|iPad|iPod/.test(navigator.userAgent)?'في Safari اضغط مشاركة ثم إضافة إلى الشاشة الرئيسية.':'افتح قائمة المتصفح واختر تثبيت التطبيق أو إضافة إلى الشاشة الرئيسية.';
 };
}
registerApp();
