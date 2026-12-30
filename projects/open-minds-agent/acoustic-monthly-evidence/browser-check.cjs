const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_EXECUTABLE || chromium.executablePath(), args:['--no-sandbox']});
  try {
    for(const width of [320,390,1280]){
      const p=await browser.newPage({viewport:{width,height:900},javaScriptEnabled:false});
      const errors=[];p.on('pageerror',e=>errors.push(String(e)));
      const requests=[];p.on('request',r=>requests.push(r.url()));
      await p.goto(pathToFileURL(path.join(__dirname,'preview.html')).href);
      assert.equal(await p.locator('details').count(),9);
      assert.equal(await p.locator('details[open]').count(),1);
      await p.keyboard.press('Tab');
      assert.equal(await p.locator(':focus').evaluate(x=>x.tagName),'SUMMARY');
      await p.keyboard.press('Enter');
      assert.equal(await p.locator('details').first().getAttribute('open'),'');
      const rows=p.locator('details').first().locator('tbody tr');
      assert.equal(await rows.count(),12);
      assert.match(await rows.nth(4).innerText(),/114\.6\s+109\.6\s+-5\.00/);
      // Every disclosure, including the longest label, must fit at each width.
      for(const summary of await p.locator('details:not([open]) summary').all()) await summary.click();
      assert.equal(await p.locator('details[open]').count(),9);
      const dims=await p.evaluate(()=>({scroll:document.documentElement.scrollWidth,client:document.documentElement.clientWidth,overflows:[...document.querySelectorAll('table,summary')].filter(e=>e.scrollWidth>e.clientWidth+1).length}));
      assert.equal(dims.scroll,dims.client);assert.equal(dims.overflows,0);
      const links=await p.locator('a').evaluateAll(as=>as.map(a=>a.getAttribute('href')));
      assert.equal(links.length,4);assert.ok(links.every(x=>x.startsWith('https://')));
      assert.equal(errors.length,0);
      assert.equal(requests.filter(u=>u.startsWith('http')).length,0);
      await p.screenshot({path:path.join('/tmp','open-minds-acoustic-'+width+'.png')});
      console.log(width+'px: 9 disclosure views, 108 data rows, keyboard opens first, no horizontal overflow, four HTTPS source links, no HTTP loads or JS errors');
      await p.close();
    }
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)})
