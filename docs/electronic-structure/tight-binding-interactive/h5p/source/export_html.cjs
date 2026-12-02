// Export the native package through Lumi and keep the browser assets split for Pages.
const {readFile, writeFile} = require('node:fs/promises');
const {createRequire} = require('node:module');
const {dirname, join, resolve} = require('node:path');

async function main() {
  const [lumiRoot, coreDir, staging, output] = process.argv.slice(2);
  if (!lumiRoot || !coreDir || !staging || !output) {
    throw new Error('usage: export_html.cjs <Lumi install> <H5P core> <staging> <player.html>');
  }
  const outputDir = dirname(resolve(output));
  const lecture = JSON.parse(await readFile(join(outputDir, '..', 'assets', 'lecture.json'), 'utf8'));
  if (!/^[0-9a-f]{12}$/.test(lecture.h5p.assetVersion)) throw new Error('Missing the generated H5P asset version.');
  const version = '?v=' + lecture.h5p.assetVersion;
  const requireLumi = createRequire(join(resolve(lumiRoot), 'package.json'));
  const {H5PConfig, fsImplementations} = requireLumi('@lumieducation/h5p-server');
  const {default: HtmlExporter} = requireLumi('@lumieducation/h5p-html-exporter/build/HtmlExporter.js');
  const {InMemoryStorage, FileContentStorage, FileLibraryStorage} = fsImplementations;
  const libraryStorage = new FileLibraryStorage(resolve(staging, 'libraries'));
  const contentStorage = new FileContentStorage(resolve(staging, 'content-storage'));
  const config = new H5PConfig(new InMemoryStorage());
  // Lumi 10.0.4 omits these core styles. Current Hub activities use their variables and icons.
  const coreTheme = await Promise.all(['h5p-theme-variables.css', 'h5p-theme.css', 'h5p-core-button.css']
    .map((filename) => readFile(join(coreDir, 'styles', filename), 'utf8')));
  const iconFont = await readFile(join(coreDir, 'fonts', 'h5p-theme.woff2'));
  const themeStyle = coreTheme.join('\n') + '\n' +
    '@font-face{font-family:h5p-theme;src:url(data:font/woff2;base64,' + iconFont.toString('base64') + ') format("woff2")}\n';
  let browserAssets;
  const template = (integration, scripts, styles, contentId) => {
    const content = integration.contents['cid-' + contentId];
    const params = JSON.parse(content.jsonContent);
    const [media] = params.interactiveVideo.video.files;
    if (media.path !== lecture.video.publicUrl || media.mime !== 'video/mp4') {
      throw new Error('The native package references a different lecture video.');
    }
    // Native imports use the published absolute URL. Pages serves this same file beside the player.
    media.path = '../' + lecture.video.path;
    params.interactiveVideo.video.startScreenOptions.poster = {path: '../assets/cover.webp', mime: 'image/webp'};
    params.interactiveVideo.video.startScreenOptions.hideStartTitle = true;
    params.interactiveVideo.video.startScreenOptions.shortStartDescription = '';
    const captionsStartOff = params.interactiveVideo.video.textTracks.defaultTrackLabel === 'Off';
    content.jsonContent = JSON.stringify(params);
    browserAssets = {
      script: 'window.H5PIntegration = ' + JSON.stringify({
        ...integration, baseUrl: '.', url: '.', ajax: {setFinished: '', contentUserData: ''},
        saveFreq: false, libraryUrl: '',
      }) + ';\n' + '{\n' +
      '  const content = window.H5PIntegration.contents[' + JSON.stringify('cid-' + contentId) + '];\n' +
      '  const params = JSON.parse(content.jsonContent);\n' +
      '  const video = params.interactiveVideo.video;\n' +
      '  video.files[0].path = new URL(video.files[0].path, document.baseURI).href;\n' +
      '  const poster = video.startScreenOptions.poster;\n' +
      '  poster.path = new URL(poster.path, document.baseURI).href;\n' +
      '  content.jsonContent = JSON.stringify(params);\n' +
      '}\n' + scripts + '\n',
      styles: themeStyle + styles,
    };
    return '<!doctype html>\n' +
      '<html lang="en" class="h5p-iframe h5p-theme">\n' +
      '<head>\n' +
      '  <meta charset="utf-8">\n' +
      '  <meta name="viewport" content="width=device-width, initial-scale=1">\n' +
      '  <title>The tight-binding model · Watch &amp; Question</title>\n' +
      '  <link rel="stylesheet" href="player-runtime.css' + version + '">\n' +
      '  <script src="player-runtime.js' + version + '" defer></script>\n' +
      '  <script src="player-bridge.js' + version + '" defer></script>\n' +
      '</head>\n' +
      '<body>\n' +
      '  <div class="h5p-content" data-content-id="' + contentId + '" data-captions-start-off="' + captionsStartOff + '"></div>\n' +
      '</body>\n' +
      '</html>\n';
  };
  const exporter = new HtmlExporter(libraryStorage, contentStorage, config, resolve(coreDir), resolve(staging), template);
  const user = {id: 'sif3008-author', name: 'SIF3008', type: 'local'};
  const html = await exporter.createSingleBundle('1', user, {language: 'en', showFrame: false});
  if (!browserAssets?.script.includes('H5P.InteractiveVideo') || !browserAssets.script.includes('data:text/vtt')) {
    throw new Error('The browser export is missing the native runtime or English captions.');
  }
  await Promise.all([
    writeFile(join(outputDir, 'player-runtime.js'), browserAssets.script, 'utf8'),
    writeFile(join(outputDir, 'player-runtime.css'), browserAssets.styles, 'utf8'),
    writeFile(resolve(output), html, 'utf8'),
  ]);
  console.log('Exported the browser activity and its English captions.');
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
