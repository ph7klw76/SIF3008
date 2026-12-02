const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const { createServer } = require('node:http');
const { createReadStream, existsSync, mkdirSync, readFileSync, statSync, writeFileSync } = require('node:fs');
const path = require('node:path');
const { chromium } = require(process.env.MAGNETIC_PLAYWRIGHT || 'playwright');

const route = '/SIF3008/docs/magnetism/magnetic-free-energy-interactive/python/lab/index.html?path=magnetic-free-energy-lab.ipynb';
const [target, reportPath] = process.argv.slice(2);
const types = { '.js': 'text/javascript', '.html': 'text/html; charset=utf-8', '.css': 'text/css',
  '.json': 'application/json', '.ipynb': 'application/json', '.wasm': 'application/wasm', '.svg': 'image/svg+xml' };
const digest = bytes => createHash('sha256').update(bytes).digest('hex');

function serve(root) {
  const absolute = path.resolve(root);
  return createServer((request, response) => {
    const relative = decodeURIComponent(new URL(request.url, 'http://localhost').pathname).replace(/^\/+/, '');
    const file = path.resolve(absolute, relative);
    if (!file.startsWith(absolute + path.sep) || !existsSync(file) || !statSync(file).isFile()) {
      response.writeHead(404).end();
      return;
    }
    response.setHeader('Content-Type', types[path.extname(file)] || 'application/octet-stream');
    createReadStream(file).pipe(response);
  });
}

async function runAll(page) {
  await page.locator('.lm-MenuBar-item').filter({ hasText: /^Run$/ }).click();
  await page.getByText('Run All Cells', { exact: true }).click();
}

async function waitForKernel(page) {
  const dialogue = page.locator('.jp-Dialog:visible').last();
  const idle = page.getByText('Python (Pyodide) | Idle', { exact: true });
  await dialogue.or(idle).first().waitFor({ timeout: 55_000 });
  if (await dialogue.count()) {
    const selector = dialogue.locator('select');
    if (await selector.count()) {
      const option = selector.locator('option').filter({ hasText: /Python \(Pyodide\)/ }).first();
      await selector.selectOption(await option.getAttribute('value'));
    }
    await dialogue.getByRole('button', { name: 'Select', exact: true }).click();
  }
  await idle.waitFor({ timeout: 60_000 });
  return idle;
}

async function editParameter(page, name, value) {
  const parameters = page.locator('.jp-CodeCell').nth(1);
  await parameters.locator('.cm-line').filter({ hasText: `${name} =` }).click();
  await page.keyboard.press('Home');
  await page.keyboard.press('Shift+End');
  await page.keyboard.insertText(`${name} = ${value}`);
  await parameters.locator('.cm-line').getByText(`${name} = ${value}`, { exact: true }).waitFor();
}

async function verifyCase(page, idle, output, plots, { damping, field, mZ, curvature }, report, evidence) {
  const firstResult = `Damping ${damping} · m_z at τ = 12: ${mZ}`;
  const secondResult = `Field ${field} T · reverse curvature: ${curvature} · threshold: 0.100 T`;
  await runAll(page);
  await output.filter({ hasText: firstResult }).waitFor({ timeout: 45_000 });
  await output.filter({ hasText: secondResult }).waitFor({ timeout: 15_000 });
  await output.filter({ hasText: 'All lab checks passed.' }).waitFor({ timeout: 15_000 });
  await idle.waitFor();
  assert.equal(await plots.count(), 2);
  const graphs = [];
  for (let index = 0; index < 2; index++) {
    const image = plots.nth(index);
    const graph = await image.evaluate(async (element) => {
      const content = await (await fetch(element.src)).text();
      const xml = new DOMParser().parseFromString(content, 'image/svg+xml');
      return {
        description: xml.documentElement.getAttribute('aria-label'),
        legends: [...xml.querySelectorAll('text')].map(label => label.textContent),
        curves: [...xml.querySelectorAll('polyline')].map(polyline => {
          const points = polyline.getAttribute('points').split(' ');
          return { length: points.length, first: points[0], last: points.at(-1) };
        }),
      };
    });
    graphs.push(graph);
    await image.evaluate(element => new Promise(resolve => {
      element.scrollIntoView({ block: 'center', behavior: 'instant' });
      requestAnimationFrame(() => requestAnimationFrame(resolve));
    }));
    await image.screenshot({ path: path.join(evidence, `pyodide-${damping}-${index + 1}.png`) });
  }
  assert.equal(graphs[0].description, 'Longitudinal component m_z versus Dimensionless time τ');
  assert.equal(graphs[1].description, 'Normalized free energy e versus Angle to field (degrees)');
  assert.ok(graphs[0].legends.includes(`Damping ${damping}`));
  assert.ok(graphs[1].legends.includes(`Selected ${field} T`));
  assert.deepEqual(graphs.map(g => g.curves.map(c => c.length)), [[601, 601], [91, 91]]);
  assert.equal(await page.locator('.jp-RenderedText.jp-mod-error').count(), 0);
  report.cases.push({ damping, field, mZ, curvature, graphs, results: (await output.allTextContents()).join('\n').trim() });
}

async function main() {
  if (!target || !reportPath) throw new Error('Usage: node check_browser.cjs PREVIEW_ROOT_OR_EXACT_LAB_URL REPORT_JSON');
  const evidence = path.dirname(path.resolve(reportPath));
  mkdirSync(evidence, { recursive: true });
  const report = { checkedAt: new Date().toISOString(), cases: [], errors: [], failedRequests: [], kernelRequests: [] };
  let server, browser;
  try {
    if (/^https?:\/\//.test(target)) {
      report.url = new URL(target).href;
    } else {
      server = serve(target);
      await new Promise((resolve, reject) => server.once('error', reject).listen(0, '127.0.0.1', resolve));
      report.url = `http://127.0.0.1:${server.address().port}${route}`;
    }
    browser = await chromium.launch({ executablePath: process.env.MAGNETIC_CHROMIUM, args: ['--disable-gpu'] });
    report.chromium = browser.version();
    const context = await browser.newContext({ viewport: { width: 1340, height: 900 } });
    const notebookName = new URL(report.url).searchParams.get('path');
    assert.equal(notebookName, 'magnetic-free-energy-lab.ipynb');
    report.notebookUrl = new URL(`../files/${notebookName}`, report.url).href;
    const openedNotebook = await context.request.get(report.notebookUrl);
    assert.equal(openedNotebook.status(), 200);
    report.notebookSha256 = digest(await openedNotebook.body());
    assert.equal(report.notebookSha256, digest(readFileSync(path.join(__dirname, notebookName))));
    const page = await context.newPage();
    page.on('pageerror', error => report.errors.push(error.message));
    page.on('requestfailed', request => report.failedRequests.push([request.url(), request.failure()?.errorText]));
    context.on('response', response => {
      if (/cdn\.jsdelivr\.net.*pyodide|pyodide-kernel-extension/.test(response.url())) {
        report.kernelRequests.push({ url: response.url(), status: response.status() });
      }
    });
    const response = await page.goto(report.url, { waitUntil: 'domcontentloaded' });
    assert.equal(response.status(), 200);
    await page.locator('.jp-CodeCell').first().waitFor({ timeout: 40_000 });
    const idle = await waitForKernel(page);
    report.kernel = await idle.textContent();
    const cells = page.locator('.jp-CodeCell');
    assert.equal(await cells.count(), 7);
    report.codeCells = await cells.count();
    const output = page.locator('.jp-OutputArea-output');
    const plots = page.locator('.jp-OutputArea-output.jp-RenderedSVG img');
    await verifyCase(page, idle, output, plots, { damping: '0.18', field: '0.050', mZ: '0.991173', curvature: '+0.500' }, report, evidence);
    await editParameter(page, 'DAMPING', '0.40');
    await editParameter(page, 'FIELD_T', '0.125');
    await verifyCase(page, idle, output, plots, { damping: '0.40', field: '0.125', mZ: '0.999955', curvature: '-0.250' }, report, evidence);
    for (const index of [0, 1]) assert.notEqual(report.cases[0].graphs[index].curves[0].last, report.cases[1].graphs[index].curves[0].last);
    assert.ok(report.kernelRequests.some(response => /pyodide(?:\.asm)?\.wasm/.test(response.url) && response.status === 200));
    assert.deepEqual(report.errors, []);
    assert.deepEqual(report.failedRequests, []);
    report.status = 'passed';
  } catch (error) {
    report.status = 'failed';
    report.problem = error.message;
    throw error;
  } finally {
    writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n');
    await browser?.close();
    server?.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
