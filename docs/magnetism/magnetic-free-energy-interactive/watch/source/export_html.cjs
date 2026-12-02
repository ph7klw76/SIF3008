// Export the staged native activity with Lumi.
const {readFile, writeFile} = require('node:fs/promises');
const {createHash} = require('node:crypto');
const {createRequire} = require('node:module');
const {join, resolve} = require('node:path');

async function main() {
  const [lumiRoot, coreDir, staging, output] = process.argv.slice(2);
  if (!lumiRoot || !coreDir || !staging || !output) {
    throw new Error('Usage: node export_html.cjs <Lumi install> <H5P core> <staging> <output directory>');
  }
  const core = resolve(coreDir);
  const install = createRequire(join(resolve(lumiRoot), 'package.json'));
  const exporterModule = '@lumieducation/h5p-html-exporter';
  if (install(exporterModule + '/package.json').version !== '10.0.4') {
    throw new Error('Install Lumi HTML Exporter 10.0.4.');
  }
  const themeFont = await readFile(join(core, 'fonts', 'h5p-theme.woff2'));
  const themeBlob = createHash('sha1').update(`blob ${themeFont.length}\0`).update(themeFont).digest('hex');
  if (themeBlob !== 'a1134c7cf8e1c5e8a09c144f6530536538b399da') {
    throw new Error('The Core theme font differs from the verified 1.28.0 asset.');
  }
  const theme = `\n@font-face{font-family:"h5p-theme";src:url("data:font/woff2;base64,${themeFont.toString('base64')}") format("woff2");font-weight:normal;font-style:normal;font-display:block}\n`;
  const mobile = '\n@media(max-width:520px){.h5p-interactive-video .h5p-bookmark-label,.h5p-interactive-video .h5p-endscreen-label{position:fixed;left:50%;bottom:46px;transform:translateX(-50%);width:max-content!important;max-width:calc(100vw - 16px);box-sizing:border-box;white-space:normal}.h5p-interactive-video .h5p-bookmark-label::after,.h5p-interactive-video .h5p-endscreen-label::after{display:none}}\n';
  const {H5PConfig, fsImplementations} = install('@lumieducation/h5p-server');
  const {default: HtmlExporter} = install(exporterModule + '/build/HtmlExporter.js');
  const {InMemoryStorage, FileContentStorage, FileLibraryStorage} = fsImplementations;
  const libraryStorage = new FileLibraryStorage(resolve(staging, 'libraries'));
  const contentStorage = new FileContentStorage(resolve(staging, 'content-storage'));
  const config = new H5PConfig(new InMemoryStorage());
  const video = JSON.parse(await readFile(resolve(output, 'timeline-derived.json'), 'utf8')).video;
  let assets;
  const template = (integration, script, styles, contentId) => {
    const scriptHeader = `window.H5PIntegration = ${JSON.stringify({
      ...integration, baseUrl: '.', url: '.', ajax: {setFinished: '', contentUserData: ''},
      postUserStatistics: false, saveFreq: false, libraryUrl: '',
    })};\n`;
    if (String(contentId) === '2') {
      return `<!doctype html>
<html lang="en" class="h5p-iframe">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>A sudden field reversal · SIF3008 practice</title>
  <style>${styles}${theme}
  body { margin:0; min-height:100dvh; height:auto; color:#17212d; background:#eef4f6; font:1rem system-ui,sans-serif }
  main { max-width:49rem; margin:0 auto; padding:clamp(1rem,4vw,3rem) clamp(1rem,4vw,2rem) }
  h1 { font-size:clamp(1.7rem,5vw,2.7rem); line-height:1.05; margin:0 0 1rem }
  .h5p-content { box-sizing:border-box; padding:clamp(.9rem,3vw,1.6rem); border:1px solid #b9ccd6; border-radius:.9rem; background:white }
  .h5p-content .h5p-question { overflow:visible; padding-bottom:1.75rem }
  .h5p-content .h5p-question-introduction { margin:0 0 .85rem }
  .h5p-content .h5p-question-introduction p { line-height:1.4 }
  .h5p-content .h5p-alternative-container { box-sizing:border-box; min-height:44px; padding:.45rem .25rem; border-top:1px solid #dde8ed }
  .h5p-content .h5p-question-buttons button { min-height:44px; padding:.4rem 1rem; border:1px solid #095d61; border-radius:.45rem; color:#fff; background:#095d61 }
  .h5p-content .h5p-question-buttons button:focus-visible { outline:3px solid #f1b550; outline-offset:3px }
  </style>
  <script>${scriptHeader}${script}</script>
</head>
<body>
  <main>
    <h1>A sudden field reversal</h1>
    <div class="h5p-content lag" data-content-id="${contentId}"></div>
  </main>
</body>
</html>\n`;
    }
    const source = JSON.parse(integration.contents['cid-' + contentId].jsonContent).interactiveVideo.video.files[0];
    if (source.path !== video.path) throw new Error('The Lumi export and native video source differ.');
    const browserSource = video.browserPath ? `{
      const content = window.H5PIntegration.contents['cid-' + ${JSON.stringify(String(contentId))}];
      const params = JSON.parse(content.jsonContent);
      params.interactiveVideo.video.files[0].path = new URL(${JSON.stringify(video.browserPath)}, location.href).href;
      content.jsonContent = JSON.stringify(params);
    }\n` : '';
    assets = {
      'player-runtime.js': scriptHeader + browserSource + script + '\n',
      'player-runtime.css': styles + theme + mobile,
    };
    return `<!doctype html>
<html lang="en" class="h5p-iframe">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Magnetic free energy and Landau–Lifshitz dynamics · Watch &amp; Question</title>
  <link rel="stylesheet" href="player-runtime.css">
  <script src="player-runtime.js" defer></script>
  <script src="player-bridge.js" defer></script>
</head>
<body>
  <div class="h5p-content lag" data-content-id="${contentId}"></div>
</body>
</html>\n`;
  };
  const exporter = new HtmlExporter(libraryStorage, contentStorage, config, core, resolve(staging), template);
  const user = {id: 'sif3008-author', name: 'SIF3008', type: 'local'};
  const html = await exporter.createSingleBundle('1', user, {language: 'en', showFrame: false});
  const practiceHtml = await exporter.createSingleBundle('2', user, {language: 'en', showFrame: false});
  if (!assets?.['player-runtime.js'].includes('H5P.InteractiveVideo')) throw new Error('Native player code is missing.');
  if (!practiceHtml.includes('H5P.MultiChoice')) throw new Error('Native practice code is missing.');
  const entries = Object.entries({
    ...assets, 'player.html': html, 'practice.html': practiceHtml,
    'player-bridge.js': await readFile(join(__dirname, 'player-bridge.js'), 'utf8'),
    'H5P-CORE-LICENSE.txt': await readFile(join(core, 'LICENSE.txt'), 'utf8'),
  }).map(([name, data]) => [name, data.replace(/\r\n/g, '\n')]);
  await Promise.all(entries.map(([name, data]) => writeFile(join(resolve(output), name), data, 'utf8')));
  const provenancePath = resolve(output, 'provenance.json');
  const provenance = JSON.parse(await readFile(provenancePath, 'utf8'));
  provenance.browserExport = {core: '1.28.0', lumiHtmlExporter: '10.0.4',
    sha256: Object.fromEntries(entries.map(([name, data]) => [name, createHash('sha256').update(data).digest('hex')]))};
  await writeFile(provenancePath, JSON.stringify(provenance, null, 2) + '\n');
  console.log(`Exported native browser runtime for ${output}.`);
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
