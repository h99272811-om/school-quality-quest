const {chromium,devices}=require('playwright');
const assert=require('node:assert/strict');
const base=process.env.SQQ_BASE||'http://127.0.0.1:36341/';
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/tmp/chromium',headless:true,args:['--no-sandbox']});
 for(const [name,settings] of [['Android',devices['Pixel 7']],['iPhone viewport',devices['iPhone 13']],['iPad viewport',devices['iPad (gen 7)']]]){
  const context=await browser.newContext({...settings,defaultBrowserType:undefined,serviceWorkers:'block'});
  const page=await context.newPage();let errors=[];page.on('pageerror',e=>errors.push(e.message));
  const checkWidth=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'horizontal overflow '+page.url());
  await page.goto(base);await page.locator('#tiles a').first().waitFor();await checkWidth();
  assert.equal((await page.locator('#install').innerText()).includes('تثبيت التطبيق'),true);
  await page.locator('#install').click();await page.locator('#installhelp').waitFor({state:'attached'});
  await page.locator('#tiles a').first().click();await page.locator('#docs a').first().waitFor();await checkWidth();
  await page.getByText('تفاصيل المرجع').first().click();await page.locator('#detail a').first().waitFor();await checkWidth();
  for(const n of [6,10,11,13,20,23,25,28]){
   await page.goto(base+'reference-quiz-v5.html?ref='+n);await page.locator('#grade').waitFor({state:'visible'});await checkWidth();
   const bank=await (await context.request.get(base+'banks/reference-'+n+'.json')).json();
   await page.locator('#next').click();await page.locator('#prev').click();await page.locator('#all').click();
   for(const mode of (n===6?['full','zero','partial','empty']:['partial'])){
    if(mode!=='full'){await page.locator('#retry').click();await page.locator('#grade').waitFor({state:'visible'});await page.locator('#all').click()}
    if(mode!=='empty'){
     const chosen=mode==='partial'?bank.questions.slice(0,3):bank.questions;
     const answers=chosen.map(q=>[q.id,mode==='zero'?q.options.findIndex(o=>o!==q.answer):q.options.indexOf(q.answer)]);
     await page.evaluate(answers=>{for(const [id,i] of answers){let el=document.querySelector('input[name="'+id+'"][value="'+i+'"]');el.checked=true}document.querySelector('#quiz').dispatchEvent(new Event('change'))},answers);
    }
    await page.locator('#grade').click();
    const score=await page.evaluate(k=>JSON.parse(localStorage.getItem(k)).score,'sqq-reference-'+n);
    assert.equal(score,mode==='full'?bank.questions.length:mode==='partial'?3:0,name+' '+n+' '+mode);
    assert.equal(await page.locator('#quiz article p:not(:empty)').count(),bank.questions.length);
   }
  }
  await page.goto(base+'selection-exams.html');await page.locator('#models a').first().click();await page.locator('#grade').waitFor({state:'visible'});await checkWidth();
  assert.deepEqual(errors,[]);console.log(name,'passed');await context.close();
 }
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
