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
  let assets;
  const template = (integration, script, styles, contentId) => {
    assets = {
      'player-runtime.js': `window.H5PIntegration = ${JSON.stringify({
        ...integration, baseUrl: '.', url: '.', ajax: {setFinished: '', contentUserData: ''},
        saveFreq: false, libraryUrl: '',
      })};\n${script}\n`,
      'player-runtime.css': styles + theme + mobile,
    };
    return `<!doctype html>
<html lang="en" class="h5p-iframe">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Exchange interaction in solids · Watch &amp; Question</title>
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
  if (!assets?.['player-runtime.js'].includes('H5P.InteractiveVideo')) throw new Error('Native player code is missing.');
  await Promise.all(Object.entries({
    ...assets, 'player.html': html,
    'player-bridge.js': await readFile(join(__dirname, 'player-bridge.js'), 'utf8'),
    'H5P-CORE-LICENSE.txt': await readFile(join(core, 'LICENSE.txt'), 'utf8'),
  }).map(([name, data]) => writeFile(join(resolve(output), name), data.replace(/\r\n/g, '\n'), 'utf8')));
  console.log(`Exported native browser runtime for ${output}.`);
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
