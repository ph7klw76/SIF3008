// Export the checked native package through Lumi with split static player assets.
const {readFile, writeFile} = require('node:fs/promises');
const {createHash} = require('node:crypto');
const {createRequire} = require('node:module');
const {dirname, join, resolve} = require('node:path');

async function main() {
  const [lumiRoot, coreDir, staging, output] = process.argv.slice(2);
  if (!output) throw new Error('usage: node export_html.cjs <Lumi install> <H5P core> <staging> <player.html>');
  const directory = dirname(resolve(output));
  const provenance = JSON.parse(await readFile(join(directory, 'provenance.json'), 'utf8'));
  const bridge = await readFile(join(__dirname, 'player-bridge.js'), 'utf8');
  const requireLumi = createRequire(join(resolve(lumiRoot), 'package.json'));
  const exporterVersion = requireLumi('@lumieducation/h5p-html-exporter/package.json').version;
  if (exporterVersion !== '10.0.4') throw new Error('Expected the vetted Lumi HTML Exporter 10.0.4.');
  const {H5PConfig, fsImplementations} = requireLumi('@lumieducation/h5p-server');
  const {default: HtmlExporter} = requireLumi('@lumieducation/h5p-html-exporter/build/HtmlExporter.js');
  const {InMemoryStorage, FileContentStorage, FileLibraryStorage} = fsImplementations;
  const libraryStorage = new FileLibraryStorage(resolve(staging, 'libraries'));
  const contentStorage = new FileContentStorage(resolve(staging, 'content-storage'));
  const config = new H5PConfig(new InMemoryStorage());
  const coreTheme = await Promise.all(['h5p-theme-variables.css', 'h5p-theme.css', 'h5p-core-button.css']
    .map((filename) => readFile(join(coreDir, 'styles', filename), 'utf8')));
  const font = await readFile(join(coreDir, 'fonts', 'h5p-theme.woff2'));
  if (createHash('sha1').update(`blob ${font.length}\0`).update(font).digest('hex') !== 'a1134c7cf8e1c5e8a09c144f6530536538b399da') {
    throw new Error('The H5P Core theme font does not match the verified 1.28.0 asset.');
  }
  const theme = coreTheme.join('\n') + '\n' +
    `@font-face{font-family:h5p-theme;src:url(data:font/woff2;base64,${font.toString('base64')}) format("woff2")}\n`;
  const mobileTooltips = '\n@media(max-width:520px){.h5p-interactive-video .h5p-bookmark-label,.h5p-interactive-video .h5p-endscreen-label{position:fixed;left:50%;bottom:46px;transform:translateX(-50%);width:max-content!important;max-width:calc(100vw - 16px);box-sizing:border-box;white-space:normal}.h5p-interactive-video .h5p-bookmark-label::after,.h5p-interactive-video .h5p-endscreen-label::after{display:none}}\n';
  let browserAssets;
  const template = (integration, scripts, styles, contentId) => {
    const contentKey = 'cid-' + contentId;
    const content = integration.contents[contentKey];
    const params = JSON.parse(content.jsonContent);
    const video = params.interactiveVideo.video;
    const [media] = video.files;
    const [caption] = video.textTracks.videoTrack;
    if (media.path !== provenance.videoPublicUrl || media.mime !== 'video/mp4') {
      throw new Error('The native package refers to a different lecture video.');
    }
    if (!caption.track.path.startsWith('data:text/vtt;base64,') ||
        createHash('sha256').update(Buffer.from(caption.track.path.split(',')[1], 'base64')).digest('hex') !== provenance.captionsSHA256) {
      throw new Error('The Lumi export does not carry the native package caption bytes.');
    }
    // Relative browser assets use the same published media route under the site prefix.
    media.path = '../' + provenance.videoPath;
    content.jsonContent = JSON.stringify(params);
    const browser = {...integration, baseUrl: '.', url: '.', ajax: {setFinished: '', contentUserData: ''},
      saveFreq: false, libraryUrl: ''};
    browserAssets = {
      script: `window.H5PIntegration = ${JSON.stringify(browser)};\n{
  const content = window.H5PIntegration.contents[${JSON.stringify(contentKey)}];
  const params = JSON.parse(content.jsonContent);
  const media = params.interactiveVideo.video.files[0];
  media.path = new URL(media.path, document.baseURI).href;
  content.jsonContent = JSON.stringify(params);
}\n${scripts}\n`,
      styles: theme + styles + mobileTooltips,
    };
    const version = createHash('sha256').update(browserAssets.script).update(browserAssets.styles)
      .update(bridge).digest('hex').slice(0, 12);
    browserAssets.assetVersion = version;
    return `<!doctype html>
<html lang="en" class="h5p-iframe h5p-theme">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Kronig–Penney Model · Watch &amp; Question</title>
  <link rel="stylesheet" href="player-runtime.css?v=${version}">
  <script src="player-runtime.js?v=${version}" defer></script>
  <script src="player-bridge.js?v=${version}" defer></script>
</head>
<body>
  <div class="h5p-content" data-content-id="${contentId}" data-captions-start-off="${video.textTracks.defaultTrackLabel === 'Off'}"></div>
</body>
</html>\n`;
  };
  const exporter = new HtmlExporter(libraryStorage, contentStorage, config, resolve(coreDir), resolve(staging), template);
  const user = {id: 'sif3008-author', name: 'SIF3008', type: 'local'};
  const html = await exporter.createSingleBundle('1', user, {language: 'en', showFrame: false});
  if (!browserAssets?.script.includes('H5P.InteractiveVideo')) throw new Error('Native Interactive Video runtime missing from browser export.');
  const files = {'player.html': html, 'player-runtime.js': browserAssets.script,
    'player-runtime.css': browserAssets.styles, 'player-bridge.js': bridge};
  await Promise.all(Object.entries(files).map(([name, data]) => writeFile(join(directory, name), data, 'utf8')));
  await writeFile(join(directory, 'provenance.json'), JSON.stringify({...provenance,
    browser: {lumiExporter: exporterVersion, h5pCore: '1.28.0', assetVersion: browserAssets.assetVersion,
      hashesSHA256: Object.fromEntries(Object.entries(files).map(([name, data]) =>
        [name, createHash('sha256').update(data).digest('hex')]))}}, null, 2) + '\n');
  console.log(`Exported the Lumi player with caption bytes matching the native archive. Asset version ${browserAssets.assetVersion}.`);
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
