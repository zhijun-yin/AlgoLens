'use strict';
// 从仓库根目录运行 node scripts/check-ui.cjs。加 --capture 可重拍 docs/preview.png。
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const path=require('node:path'), fs=require('node:fs');
const {pathToFileURL}=require('node:url');

async function check(){
  const browser=await chromium.launch({channel:'chrome',headless:true});
  try{
    const page=await browser.newPage({viewport:{width:1340,height:880},locale:'zh-CN'}), errors=[];
    page.setDefaultTimeout(5000);
    page.on('pageerror',e=>errors.push(e.message));
    const goto=file=>page.goto(pathToFileURL(path.resolve(file)).href);
    async function shot(){
      if(process.argv.includes('--capture')){
        fs.mkdirSync('docs',{recursive:true});
        await page.screenshot({path:'docs/preview.png',fullPage:true});
      }
    }
    await goto('demo/index.html');
    await shot();
    await page.selectOption('#metric','comparisons');
    assert.ok((await page.locator('#values').innerText()).includes('33,550,336'));
    await page.click('#shapes button:first-child');
    await page.click('#scale');
    await page.click('tr[data-j="2"]');
    assert.ok((await page.locator('#size').innerText()).includes('512'));
    const [file]=await Promise.all([page.waitForEvent('download'),page.click('#export')]);
    assert.equal(JSON.parse(fs.readFileSync(await file.path())).runs,350);
    await goto('demo/sum/index.html');
    assert.equal(await page.locator('option').count(),2);
    await page.setViewportSize({width:390,height:820});
    assert.ok(await page.evaluate(()=>document.body.scrollWidth<=innerWidth));
    assert.deepEqual(errors,[]);
    console.log('AlgoLens · Chrome '+browser.version()+' 界面验收通过');
  }finally{
    await browser.close();
  }
}
check().catch(e=>{console.error(e);process.exitCode=1});
