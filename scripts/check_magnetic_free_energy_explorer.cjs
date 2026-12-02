const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require(process.env.MAGNETIC_PLAYWRIGHT || 'playwright');

async function check(browser, url, viewport, directory) {
  const page = await browser.newPage({viewport, isMobile: viewport.width < 500, hasTouch: viewport.width < 500});
  const errors = [];
  page.on('pageerror', (error) => errors.push(error.message));
  try {
    const response = await page.goto(url, {waitUntil: 'domcontentloaded'});
    if (response) assert.ok(response.ok(), `Cannot open ${url}`);
    assert.match(await page.locator('h1').innerText(), /^Magnetic\s+free energy$/);
    await page.waitForFunction(() => document.querySelector('#motion-result').textContent.includes('7.6°'));
    assert.equal(await page.locator('iframe#watch-player').count(), 1);
    assert.equal(await page.locator('#damping-value').textContent(), '0.18');
    if (directory) await page.screenshot({path: path.join(directory, `lesson-${viewport.width}.png`)});
    await page.locator('#damping').press('Home');
    await page.waitForFunction(() => document.querySelector('#motion-result').textContent.includes('60.0° and Δe = 0.000'));
    const noDamping = await page.locator('#motion-result').textContent();
    await page.locator('#tilt').press('End');
    await page.waitForFunction(() => document.querySelector('#motion-result').textContent.includes('170.0°'));
    await page.getByRole('button', {name: 'Energy landscape'}).click();
    await page.waitForFunction(() => document.querySelector('#landscape-result').textContent.includes('0.125 at 120.0°'));
    await page.locator('#ratio').press('End');
    await page.waitForFunction(() => document.querySelector('#landscape-result').textContent.includes('unstable under a small tilt'));
    const strongField = await page.locator('#landscape-result').textContent();
    await page.locator('#ratio').press('Home');
    await page.waitForFunction(() => document.querySelector('#landscape-result').textContent.includes('degenerate with 0°'));
    const zeroField = await page.locator('#landscape-result').textContent();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    assert.ok(overflow <= 1, `Horizontal overflow of ${overflow} pixels at ${viewport.width}px`);
    const plotted = await page.locator('#landscape-chart').evaluate((canvas) => {
      const {data} = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height);
      return data.some((value, index) => index % 4 === 0 && value < 20 && data[index+1] > 85 && data[index+2] > 95 && data[index+3] === 255);
    });
    assert.ok(plotted, `Energy curve missing at ${viewport.width}px`);
    if (directory) await page.locator('#explore').screenshot({path: path.join(directory, `explorer-${viewport.width}.png`)});
    assert.deepEqual(errors, [], `Browser errors at ${viewport.width}px`);
    return {viewport, noDamping, strongField, zeroField, overflow, plotted, errors};
  } finally {
    await page.close();
  }
}

async function main() {
  const [target, directory] = process.argv.slice(2);
  const localFile = path.join(__dirname, '..', 'docs', 'magnetism', 'magnetic-free-energy-interactive', 'index.html');
  const url = target || pathToFileURL(localFile).href;
  if (directory) await fs.mkdir(directory, {recursive: true});
  const browser = await chromium.launch({executablePath: process.env.MAGNETIC_CHROMIUM, headless: true});
  try {
    const viewports = [{width: 1360, height: 900}, {width: 768, height: 1024}, {width: 390, height: 844}];
    const results = await Promise.all(viewports.map((viewport) => check(browser, url, viewport, directory)));
    const evidence = JSON.stringify({url, checkedAt: new Date().toISOString(), results}, null, 2) + '\n';
    if (directory) await fs.writeFile(path.join(directory, 'explorer-verification.json'), evidence);
    console.log(evidence);
  } finally {
    await browser.close();
  }
}

main().catch((error) => {console.error(error); process.exitCode = 1;});
