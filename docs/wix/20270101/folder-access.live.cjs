// Public, signed-out navigation and reversible selection only. No downloads or submissions.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{chromium,devices}=require('playwright')
const base='https://www.salus.solutions/discoverylibrary-old'
const args=process.argv.slice(2),live=args.includes('--live')
const read=n=>fs.readFileSync(path.resolve(__dirname,n),'utf8').trim().replace(/\r/g,'')
const previous=read(fs.existsSync(path.resolve(__dirname,'existing-wix-file-controls-on-topic-cards-r4.html'))?'existing-wix-file-controls-on-topic-cards-r4.html':'../20261231/existing-wix-file-controls-on-topic-cards-r4.html')
const current=read('existing-wix-file-controls-on-topic-cards-r5.html')
const routes=[...previous.matchAll(/'([a-f0-9-]{36})'/g)].map(m=>base+'/'+m[1])
assert.equal(new Set(routes).size,3)
assert.deepEqual([...current.matchAll(/'([a-f0-9-]{36})'/g)].map(m=>base+'/'+m[1]),routes)
assert(Buffer.byteLength(current)<=15000)
const delta=current.slice(current.indexOf('const folderNames'),current.indexOf('let last,watch,frame'))
assert(delta&& !/\.click\(|\.checked\s*=|fetch\(|storage|cookie|postMessage|innerHTML|\.submit\(|\.value\b|disabled\s*=/i.test(delta))
const axe=process.env.SALUS_AXE_LOCAL&&fs.readFileSync(process.env.SALUS_AXE_LOCAL,'utf8')
let jobs=routes.flatMap((url,i)=>[390,1366,320,412].map(w=>({url,i,w})))
if(args.includes('--quick'))jobs=jobs.filter(j=>[390,1366].includes(j.w)&&j.i===2)
const run=process.env.SALUS_RUN_LABEL||''
assert(/^[a-z0-9-]{0,14}$/.test(run))
const log=run&&path.join(__dirname,run+'.ndjson')
assert(!log||!fs.existsSync(log))
;(async()=>{
 const b=await chromium.launch({executablePath:process.env.SALUS_TEST_CHROME||chromium.executablePath(),args:['--mute-audio']})
 async function work(){
 while(jobs.length){
 const {url,i,w}=jobs.shift()
 const p=await b.newPage({...(w===412?devices['Pixel 7']:w<600?devices['iPhone 13']:{}),viewport:{width:w,height:870},screen:{width:w,height:870},deviceScaleFactor:1,serviceWorkers:'block',acceptDownloads:false,reducedMotion:'reduce'})
 p.setDefaultTimeout(6200)
 const row={i,w,live,at:new Date().toISOString()}
 try{
 let download=false
 p.on('download',d=>{download=true;d.cancel()})
 if(!live)await p.route(url,async route=>{
  const r=await route.fetch()
  const html=(await r.text()).replace(/\r/g,'')
  row.before=html.split(previous).length-1
  if(row.before!==1)return route.fulfill({response:r})
  await route.fulfill({response:r,body:html.replace(previous,()=>current)})
 })
 const r=await p.goto(url,{waitUntil:'domcontentloaded',timeout:38000})
 row.status=r.status();if([429,503].includes(row.status))jobs.length=0
 assert.equal(row.status,200)
 assert.equal((await r.text()).replace(/\r/g,'').split(current).length,2,'source')
 const root=p.getByRole('region',{name:'File Share',exact:true})
 await root.locator('[role=table][aria-label]').waitFor()
 await p.waitForTimeout(1700)
 const files=root.locator('[role=row] [role=cell] [title]').filter({visible:true})
 row.files=await files.count()
 assert(row.files>0)
 const scan=async()=>{
 if(!axe)return []
 if(!await p.evaluate(()=>!!window.axe))await p.addScriptTag({content:axe})
 return p.evaluate(async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']},iframes:false,resultTypes:['violations']});return r.violations.map(v=>[v.id,v.nodes.length,String(v.nodes[0]?.target).slice(0,102),v.nodes[0]?.failureSummary?.slice(0,98)])})
 }
 row.findings=await scan()
 row.wide=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
 row.blank=await p.getByRole('button',{name:'',exact:true}).count()
 row.dim=await files.evaluateAll(xs=>xs.map(x=>[x.clientWidth,x.scrollWidth,x.clientHeight,x.scrollHeight]))
 const top=root.locator('#sortContainer button[aria-haspopup="menu"]')
 await top.scrollIntoViewIfNeeded();await p.waitForTimeout(400)
 if(run&&i===2)await p.screenshot({path:path.join(__dirname,run+'-'+w+'.jpg'),quality:82,fullPage:true})
 const menus=p.getByRole('menu')
 if(w<600){
 const menu=root.getByRole('button',{name:'File options',exact:true})
 assert.equal(await menu.count(),1)
 if(w===412)await menu.tap();else await menu.press('Enter')
 await menus.first().waitFor({state:'visible'})
 row.more=true
 await p.keyboard.press('Escape')
 await menus.first().waitFor({state:'hidden'})
 }
 const select=root.locator('input[type="checkbox"][tabindex="0"]')
 if(w>=600){
 row.checks=await select.count()
 const box=select.last()
 const checked=()=>box.evaluate(e=>[e.checked,e.closest('[data-hook="checkbox-wrapper"]').getAttribute('data-checked'),e.getAttribute('aria-label')?.startsWith('Select '),e===document.activeElement])
 row.off=await checked();await box.press('Space');await p.waitForTimeout(480)
 row.space=await checked()
 await box.press('Space');await p.waitForTimeout(480)
 row.undo=await checked()
 const tick=box.locator('..')
 await tick.click({timeout:3200});await p.waitForTimeout(350);row.pointer=await checked()
 await tick.click({timeout:3200});await p.waitForTimeout(350);row.restored=await checked()
 }
 if(w===412)await top.tap();else await top.press('Enter')
 await p.waitForTimeout(470)
 row.open=await top.getAttribute('aria-expanded')
 row.menu=await menus.getByRole('menuitem').count()
 await p.keyboard.press('Escape');await p.waitForTimeout(530)
 row.closed=await top.getAttribute('aria-expanded')
 row.focus=await top.evaluate(el=>[document.activeElement===el,document.activeElement.tagName,document.activeElement.id])
 assert.equal(row.focus[0],true,'focus after Sort menu')
 assert(row.dim.every(([w,x,h,y])=>w+2>=x&&h+2>=y),'full filenames')
 row.after=await scan()
 assert(!row.blank&&row.wide<2&&row.open==='true'&&row.menu>1&&row.closed==='false'&&!download&&p.url()===url)
 if(w>=600)assert(row.checks===row.files+1&&[row.space,row.pointer].every(z=>z[0]&&z[1]==='true'&&z[2])&&[row.off,row.undo,row.restored].every(z=>!z[0]&&z[1]==='false'&&z[2]))
 assert.deepEqual(row.findings,[])
 assert.deepEqual(row.after,[])
 row.ok=true
 }catch(e){row.error=e.message.split('\n')[0].slice(0,150);process.exitCode=1}
 finally{await p.close();if(log)fs.appendFileSync(log,JSON.stringify(row)+'\n');console.log(JSON.stringify(row.ok?{i,w,ok:true}:row))}
 }
 }
 try{await Promise.all([work(),work()])}finally{await b.close()}
})()
