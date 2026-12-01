// Create a self-contained player with Lumi from the extracted native package.
const {readFile, writeFile} = require('node:fs/promises');
const {createRequire} = require('node:module');
const {dirname, join, resolve} = require('node:path');

async function main() {
  const [lumiRoot, coreDir, staging, output] = process.argv.slice(2);
  if (!lumiRoot || !coreDir || !staging || !output) {
    throw new Error('usage: export_html.cjs <Lumi install> <H5P core> <staging> <player.html>');
  }
  const requireLumi = createRequire(join(resolve(lumiRoot), 'package.json'));
  const {H5PConfig, fsImplementations} = requireLumi('@lumieducation/h5p-server');
  const {default: HtmlExporter} = requireLumi('@lumieducation/h5p-html-exporter/build/HtmlExporter.js');
  const {InMemoryStorage, FileContentStorage, FileLibraryStorage} = fsImplementations;
  const libraryStorage = new FileLibraryStorage(resolve(staging, 'libraries'));
  const contentStorage = new FileContentStorage(resolve(staging, 'content-storage'));
  const config = new H5PConfig(new InMemoryStorage());
  let browserAssets;
  const template = (integration, scripts, styles, contentId) => {
    browserAssets = {
      script: `window.H5PIntegration = ${JSON.stringify({
        ...integration, baseUrl: '.', url: '.', ajax: {setFinished: '', contentUserData: ''},
        saveFreq: false, libraryUrl: '',
      })};\n${scripts}\n`,
      styles,
    };
    return `<!doctype html>
<html lang="en" class="h5p-iframe">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Drude lecture video with questions</title>
  <link rel="stylesheet" href="player-runtime.css">
  <script src="player-runtime.js" defer></script>
  <script src="player-bridge.js" defer></script>
</head>
<body>
  <div class="h5p-content lag" data-content-id="${contentId}"></div>
</body>
</html>\n`;
  };
  const exporter = new HtmlExporter(libraryStorage, contentStorage, config, resolve(coreDir), resolve(staging), template);
  const user = {id: 'sif3008-author', name: 'SIF3008', type: 'local'};
  const html = await exporter.createSingleBundle('1', user, {language: 'en', showFrame: false});
  const bridge = await readFile(join(__dirname, 'player-bridge.js'), 'utf8');
  if (!browserAssets?.script.includes('H5P.InteractiveVideo') || !bridge.includes('connectDrudeLecture')) {
    throw new Error('Expected a native Interactive Video player and the chapter bridge in the export.');
  }
  const directory = dirname(resolve(output));
  await Promise.all([
    writeFile(join(directory, 'player-runtime.js'), browserAssets.script, 'utf8'),
    writeFile(join(directory, 'player-runtime.css'), browserAssets.styles, 'utf8'),
    writeFile(join(directory, 'player-bridge.js'), bridge, 'utf8'),
  ]);
  await writeFile(resolve(output), html, 'utf8');
  console.log(`Exported ${Buffer.byteLength(html).toLocaleString()} bytes of HTML and ${Buffer.byteLength(browserAssets.script).toLocaleString()} bytes of H5P JavaScript.`);
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
