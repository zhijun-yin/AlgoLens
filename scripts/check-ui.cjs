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
    async function shot(name='preview'){
      if(process.argv.includes('--capture')){
        fs.mkdirSync('docs',{recursive:true});
        await page.screenshot({path:'docs/'+name+'.png',fullPage:true});
      }
    }
    await goto('index.html');
    await shot('lab');
    assert.match(await page.innerText('#fast'),/8,191/);
    await page.click('#time');
    assert.match(await page.innerText('#slow'),/µs/);
    await page.locator('#size').press('Home');
    assert.match(await page.innerText('#n'),/256/);
    await page.selectOption('#shape','随机整数');
    await page.click('#cmp');
    await page.setViewportSize({width:360,height:800});
    assert.ok(await page.evaluate(()=>document.body.scrollWidth<=innerWidth));
    await page.setViewportSize({width:1340,height:880});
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
    await goto('demo/window/index.html');
    assert.match(await page.innerText('#validation'), /21,324/);
    await page.selectOption('#metric','comparisons');
    assert.match(await page.innerText('#values'),/12,578,815/);
    await goto('demo/failure/index.html');
    assert.ok(await page.isVisible('#replay'));
    assert.equal(await page.inputValue('#mode'),'late');
    assert.match(await page.innerText('#match'),/同样的错误/);
    await shot('failure');
    await page.click('#prev');
    assert.equal(await page.innerText('#current'),'1');
    await page.click('#jump');
    assert.equal(await page.innerText('#current'),'2');
    await page.selectOption('#mode','correct');
    assert.match(await page.innerText('#match'),/不同/);
    await page.setViewportSize({width:390,height:820});
    assert.ok(await page.evaluate(()=>document.body.scrollWidth<=innerWidth));
    assert.deepEqual(errors,[]);
    console.log('AlgoLens · Chrome '+browser.version()+' 界面验收通过');
  }finally{
    await browser.close();
  }
}
check().catch(e=>{console.error(e);process.exitCode=1});
