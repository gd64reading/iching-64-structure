// Optional real-browser smoke test. Requires Playwright outside the Skill.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname,'..');
const mime = {'.html':'text/html','.js':'text/javascript','.json':'application/json','.svg':'image/svg+xml'};
const server = http.createServer((req,res)=>{
  const url = new URL(req.url,'http://localhost');
  const f = path.resolve(root,'.'+decodeURIComponent(url.pathname)+(url.pathname.endsWith('/')?'index.html':''));
  if(!f.startsWith(root+path.sep)){res.writeHead(403).end();return;}
  fs.readFile(f,(error,bytes)=>{if(error){res.writeHead(404).end();return;}res.writeHead(200,{'Content-Type':mime[path.extname(f)]||'application/octet-stream'}).end(bytes);});
});
(async()=>{
 let browser;
 try{
  await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(0,'127.0.0.1',resolve);});
  browser=await chromium.launch({headless:true,...(process.env.BROWSER_CHANNEL?{channel:process.env.BROWSER_CHANNEL}:{}),args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const url=`http://127.0.0.1:${server.address().port}/viewer/`;
  const ctx=await browser.newContext({viewport:{width:1440,height:1000}});
  const page=await ctx.newPage(), errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(url);await page.locator('#scene canvas').waitFor({timeout:20000});
  await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('7 vertices / 6 edges')&&!document.querySelector('#error').textContent);
  const canvas=page.locator('#scene canvas'), box=await canvas.boundingBox();assert.ok(box.width>0&&box.height>0);
  const gl=await canvas.evaluate(c=>{const g=c.getContext('webgl2');return g?{version:g.getParameter(g.VERSION),renderer:g.getParameter(g.RENDERER)}:null;});assert.ok(gl);console.log('WebGL context:',JSON.stringify(gl));
  const original=await canvas.screenshot();
  // Default focus 34; top spoke is L1, vertex 2. Click its actual mesh.
  const scale=box.height/(2*10*Math.tan(21*Math.PI/180));
  await page.mouse.click(box.x+box.width/2,box.y+box.height/2-2.15*scale);
  await page.waitForFunction(()=>document.querySelector('#focus').value==='2');
  await page.selectOption('#dimension','6');await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('2 vertices / 1 edges'));
  await page.selectOption('#focus','34');await page.selectOption('#dimension','0');
  await page.mouse.move(box.x+box.width/2,box.y+box.height/2);await page.mouse.wheel(0,-350);await page.waitForTimeout(200);assert.notDeepEqual(await canvas.screenshot(),original,'zoom must change rendered image');
  await page.click('#reset');await page.check('#overview');await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('64 vertices / 192 edges'));
  const before=await canvas.screenshot();await page.mouse.move(box.x+box.width*.5,box.y+box.height*.5);await page.mouse.down();await page.mouse.move(box.x+box.width*.67,box.y+box.height*.65,{steps:12});await page.mouse.up();await page.waitForTimeout(200);assert.notDeepEqual(await canvas.screenshot(),before,'overview rotation must change rendered image');
  await page.selectOption('#dimension','3');await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('64 vertices / 32 edges'));
  await page.uncheck('#overview');await page.selectOption('#dimension','0');await page.click('#reset');
  await page.locator('#neighbors button').first().click();await page.waitForFunction(()=>document.querySelector('#focus').value==='2');
  assert.deepEqual(errors,[]);assert.equal(await page.locator('#error').textContent(),'');
  const evidence=process.env.BROWSER_EVIDENCE_DIR;if(evidence){fs.mkdirSync(evidence,{recursive:true});await page.screenshot({path:path.join(evidence,'exact-local.png'),fullPage:true});}
  console.log('PASS: real WebGL, mesh click, list click, zoom, rotation, filter, mode switch, reset');
  const fallback=await ctx.newPage();await fallback.route('**/node_modules/three/**',route=>route.abort());await fallback.goto(url);
  await fallback.waitForFunction(()=>document.querySelector('#error').textContent.includes('3D unavailable'));
  const checked=await fallback.evaluate(()=>{const focus=document.querySelector('#focus'),dimension=document.querySelector('#dimension'),overview=document.querySelector('#overview'),count=document.querySelector('#status'),list=document.querySelector('#neighbors');let n=0;for(let v=0;v<64;v++){focus.value=String(v);focus.dispatchEvent(new Event('change'));const labels=[...list.querySelectorAll('button')].map(x=>x.textContent);for(let i=1;i<=6;i++)if(!labels[i-1].endsWith(`v:${v^(1<<(6-i))}`))throw Error('Bad neighbor '+v+' '+i);for(const global of [false,true]){overview.checked=global;overview.dispatchEvent(new Event('change'));for(let d=0;d<=6;d++){dimension.value=String(d);dimension.dispatchEvent(new Event('change'));const expected=global?`64 vertices / ${d?32:192} edges`:`${d?2:7} vertices / ${d?1:6} edges`;if(!count.textContent.includes(expected))throw Error('Bad view '+v+' '+d);n++;}}}return n;});assert.equal(checked,896);
  await fallback.selectOption('#focus','34');await fallback.locator('#neighbors button').first().click();assert.equal(await fallback.locator('#focus').inputValue(),'2');
  if(evidence)await fallback.screenshot({path:path.join(evidence,'fallback.png'),fullPage:true});
  console.log('PASS: dependency-failure fallback, 896 view states, neighbor navigation');
 }finally{if(browser)await browser.close();server.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
