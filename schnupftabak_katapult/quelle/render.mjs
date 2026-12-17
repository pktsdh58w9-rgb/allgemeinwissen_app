import { chromium } from 'playwright';
import fs from 'fs';
const [,, scenesFile] = process.argv;
const scenes = JSON.parse(fs.readFileSync(scenesFile));
const browser = await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const page = await browser.newPage({viewport:{width:1400,height:1000}});
page.on('console', m => { if (m.type()==='error') console.log('ERR', m.text()); });
await page.goto('http://127.0.0.1:8765/viewer.html');
await page.waitForFunction(() => window.ready);
for (const sc of scenes) {
  await page.setViewportSize({width:sc.w||1400,height:sc.h||1000});
  await page.evaluate(s => window.renderScene(s), sc);
  await page.locator('canvas').screenshot({path: sc.out});
  console.log('ok', sc.out);
}
await browser.close();
