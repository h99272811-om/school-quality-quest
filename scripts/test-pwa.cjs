const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/tmp/chromium',headless:true,args:['--no-sandbox']});
 const context=await browser.newContext(),page=await context.newPage(),base=process.env.SQQ_BASE||'http://127.0.0.1:36341/';
 await page.goto(base);await page.evaluate(async()=>{await navigator.serviceWorker.ready;if(!navigator.serviceWorker.controller)await new Promise(r=>navigator.serviceWorker.addEventListener('controllerchange',r,{once:true}))});
 const keys=await page.evaluate(()=>caches.keys());assert(keys.some(k=>k.startsWith('sqquest-unified-')));
 await context.setOffline(true);
 await page.goto(base+'reference-quiz-v5.html?ref=28');await page.locator('#grade').waitFor({state:'visible'});
 await page.locator('#grade').click();assert((await page.locator('#score').innerText()).includes('0 / 21'));
 assert(await page.evaluate(()=>JSON.parse(localStorage.getItem('sqq-reference-28')).score===0));
 await page.goto(base+'reference-quiz-v5.html?ref=6');await page.locator('#grade').waitFor({state:'visible'});
 console.log('Service worker installed, offline reference 28 and 6 loaded, score saved.');
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
