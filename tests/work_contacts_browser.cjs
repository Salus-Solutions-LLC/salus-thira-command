const {chromium,webkit,devices}=require('playwright'),assert=require('node:assert/strict'),url='http://127.0.0.1:'+process.argv[2],dir=process.env.SALUS_CONTACT_TEST_IMAGES;
const apple=process.argv.includes('--apple');
(async()=>{const b=apple?await webkit.launch():await chromium.launch({executablePath:process.env.SALUS_TEST_CHROMIUM||undefined});
const profiles=apple?['iPhone SE','iPhone 13','iPhone 13 landscape','iPad Pro 11','iPad Pro 11 landscape','Desktop Safari']:[1366,412,360];
try{for(const profile of profiles){
 const w=apple?devices[profile].viewport.width:profile;
 const p=await b.newPage(apple?{...devices[profile],deviceScaleFactor:1}:w===1366?{viewport:{width:w,height:900}}:{...devices['Pixel 7'],viewport:{width:w,height:830},deviceScaleFactor:1});
 const errors=[];
 p.on('pageerror',e=>errors.push(e.message));
 p.setDefaultTimeout(5500);
 await p.route('**/*',r=>r.request().url().startsWith(url+'/')||r.request().url().startsWith('blob:'+url+'/')?r.continue():r.abort());
 await p.goto(url);
 const click=async name=>p.getByRole('button',{name,exact:true}).first().click();
 await p.locator('#work-contact-launch').click();
 await click('Paste text or QR data');
 await p.locator('#work-contacts textarea').fill('BEGIN:VCARD\nFN:Avery '+w+'\nORG:Example Company\nEMAIL:fixture'+w+'@example.org\nEND:VCARD');
 await click('Read text');
 const form=p.locator('#work-contacts form');
 await form.waitFor();
 assert.equal(await form.locator('[name=name]').inputValue(),'Avery '+w);
 await form.locator('[name=followup]').fill('2020-01-01');
 await p.getByLabel(/I verified/).check();
 await click('Save contact');
 await p.getByText('Saved.',{exact:true}).waitFor();
 await click('Refresh');
 await p.locator('#work-contacts article').first().waitFor();
 if(dir)await p.screenshot({path:dir+'contacts'+w+'.png'});
 const overflow=()=>p.locator('#work-contacts').evaluate(e=>e.scrollWidth-e.clientWidth);
 assert.equal(await overflow(),0);
 await click('Open');
 await form.waitFor();
 assert.equal(await overflow(),0);
 if(dir)await p.screenshot({path:dir+'edit'+w+'.png'});
 await click('Back to list');
 const picker=p.waitForEvent('filechooser');
 await click('Scan contact');const f=await picker;
 assert.equal(await f.element().getAttribute('capture'),'environment');
 if(apple){
   assert.match(await f.element().getAttribute('accept'),/image\/heic/);
   let sent=0;
   p.on('request',req=>{if(req.url().endsWith('/scan'))sent++});
   await f.setFiles([{name:'invalid.heic',mimeType:'image/heic',buffer:Buffer.from('invalid')}]);
   await p.getByText(/could not be converted/).waitFor();
   assert.equal(sent,0);
   await click('Back');
   // Provide known decodable pixels under a HEIF filename to exercise the
   // re-encoder separately from device-specific HEIF codec availability.
   const pixels=await p.evaluate(()=>{
     const c=document.createElement('canvas');
     c.width=360;c.height=160;
     const ctx=c.getContext('2d');ctx.fillStyle='#fff';ctx.fillRect(0,0,360,160);
     ctx.fillStyle='#222';ctx.font='22px sans-serif';ctx.fillText('Synthetic contact',16,40);
     return c.toDataURL('image/png').split(',')[1];
   });
   await p.evaluate(()=>{
     const original=window.fetch;
     window.fetch=async (url,opts)=>{
       if(String(url).endsWith('/scan')){
         const bytes=new Uint8Array(await opts.body.slice(0,2).arrayBuffer());
         window.isJPEG=opts.body.type==='image/jpeg' && bytes[0]===255 && bytes[1]===216;
         window.fetch=original;
       }
       return original.call(window,url,opts);
     };
   });
   let converted=false;
   await p.route('**/work-contacts/scan',async r=>{
     const req=r.request();
     converted=req.headers()['content-type']==='image/jpeg';
     await r.fulfill({json:{text:'Synthetic contact',fields:{name:'Synthetic contact'}}});
   });
   const photo=p.waitForEvent('filechooser');
   await click('Scan contact');
   await (await photo).setFiles([{name:'sample.heif',mimeType:'image/png',buffer:Buffer.from(pixels,'base64')}]);
   await p.waitForFunction(()=>window.isJPEG===true);
   await form.waitFor();
   assert(converted);
   assert.equal(await form.locator('[name=name]').inputValue(),'Synthetic contact');
   await p.unroute('**/work-contacts/scan');
   await click('Back to list');
 }else await f.setFiles([]);
 await click('New contact');
 await form.locator('[name=name]').fill('Avery '+w);
 await form.locator('[name=email]').fill('fixture'+w+'@example.org');
 await p.getByLabel(/I verified/).check();
 await click('Save contact');
 await p.getByText('Compare with existing contacts').waitFor();
 await p.getByRole('button',{name:/Review update/}).first().click();
 await form.locator('[name=title]').fill('Example Director');
 await p.getByLabel(/I verified/).check();
 await click('Save contact');
 await p.getByText('Saved.',{exact:true}).waitFor();
 await p.getByText(/Example Director/).first().waitFor();
 await p.evaluate(()=>{
   window.BarcodeDetector=class {
     async detect(file){
       return [{rawValue:'BEGIN:VCARD\nFN:QR '+file.name+'\nEMAIL:'+file.name+'@example.org\nEND:VCARD'}];
     }
   };
 });
 const choice=p.waitForEvent('filechooser');
 await click('Import photos');
 const batch=await choice;
 assert(batch.isMultiple());
 await batch.setFiles(['first','second'].map(part=>({name:part+w+'.png',mimeType:'image/png',buffer:Buffer.from('QR fixture')})));
 await form.waitFor();
 assert.equal(await form.locator('[name=name]').inputValue(),'QR first'+w+'.png');
 await click('Skip to next');
 await p.waitForFunction(w=>document.querySelector('#work-contacts input[name=name]')?.value==='QR second'+w+'.png',w);
 await p.getByLabel(/I verified/).check();
 await click('Save contact');
 await p.getByText('Saved.',{exact:true}).waitFor();
 assert.equal(await p.locator('article strong').filter({hasText:'QR first'+w}).count(),0);
 assert.equal(await p.locator('article strong').filter({hasText:'QR second'+w}).count(),1);
 await click('Close');await p.waitForTimeout(80);
 assert.equal(await p.locator('#work-contacts').count(),0);assert.deepEqual(errors,[]);
 console.log('PASS',w);
 await p.close();
}}finally{await b.close()}})()
