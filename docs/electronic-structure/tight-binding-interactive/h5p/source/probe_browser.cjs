// Verify the actual Lumi player with Playwright Core and Chrome.
const assert = require('node:assert/strict');
const {createReadStream, mkdirSync, readFileSync, statSync, writeFileSync} = require('node:fs');
const {createServer} = require('node:http');
const {createRequire} = require('node:module');
const {extname, join, resolve, sep} = require('node:path');

const [playwright, chrome, lessonDirectory, evidenceDirectory, target, provisionalMedia] = process.argv.slice(2);
if (!target) {
  throw new Error('usage: node probe_browser.cjs <Playwright install> <Chrome> <lesson directory> <evidence directory> <local|public URL> [local fixture MP4]');
}
const {chromium} = createRequire(join(resolve(playwright), 'package.json'))('playwright-core');
const local = target === 'local';
const localPrefix = '/SIF3008/docs/electronic-structure/tight-binding-interactive/';
const lesson = resolve(lessonDirectory);
const evidencePath = resolve(evidenceDirectory);
const configuration = JSON.parse(readFileSync(join(lesson, 'assets', 'lecture.json'), 'utf8'));
const authored = JSON.parse(readFileSync(join(lesson, 'h5p', 'content.json'), 'utf8'));
const provenance = JSON.parse(readFileSync(join(lesson, 'h5p', 'provenance.json'), 'utf8'));
const narrated = configuration.video.timingMode !== 'captioned-visual-reading-intervals';
const evidence = {
  status: 'running',
  environment: provisionalMedia ? 'isolated development fixture with provisional media' : local ? 'local release' : 'public release',
  timestamp: new Date().toISOString(),
  videoSHA256: configuration.video.sha256,
  checks: [],
  errors: [],
};
const mediaPath = resolve(provisionalMedia ?? join(lesson, configuration.video.path));
const poll = {timeout: 15000, polling: 100};
const mimeType = {'.css': 'text/css', '.html': 'text/html', '.js': 'text/javascript',
                  '.json': 'application/json', '.mp4': 'video/mp4', '.webp': 'image/webp', '.vtt': 'text/vtt'};
const now = (frame) => frame.evaluate(() => H5P.instances[0].video.getCurrentTime());
const sleep = (ms) => new Promise((done) => setTimeout(done, ms));
const waitNear = (frame, seconds, tolerance = 0.8) => frame.waitForFunction(
  ([value, radius]) => Math.abs(H5P.instances[0].video.getCurrentTime() - value) < radius, [seconds, tolerance], poll);

function sendFile(request, response, file) {
  const size = statSync(file).size;
  const range = /^bytes=(\d+)-(\d*)$/.exec(request.headers.range ?? '');
  const start = range ? Number(range[1]) : 0;
  const end = range?.[2] ? Math.min(size - 1, Number(range[2])) : size - 1;
  if (start > end || end >= size) {
    response.writeHead(416, {'Content-Range': 'bytes */' + size}).end();
    return;
  }
  response.writeHead(range ? 206 : 200, {
    'Content-Type': mimeType[extname(file)] ?? 'application/octet-stream',
    'Accept-Ranges': 'bytes',
    'Content-Length': end - start + 1,
    ...(range ? {'Content-Range': 'bytes ' + start + '-' + end + '/' + size} : {}),
  });
  if (request.method === 'HEAD') response.end();
  else {
    const stream = createReadStream(file, {start, end});
    response.on('close', () => stream.destroy());
    stream.on('error', () => response.destroy());
    stream.pipe(response);
  }
}

const server = local && createServer((request, response) => {
  const name = new URL(request.url, 'http://127.0.0.1').pathname;
  if (!name.startsWith(localPrefix)) return response.writeHead(404).end();
  const relative = decodeURIComponent(name.slice(localPrefix.length)) || 'index.html';
  const file = resolve(lesson, relative);
  if (!file.startsWith(lesson + sep)) return response.writeHead(404).end();
  try {
    sendFile(request, response, relative === configuration.video.path ? mediaPath : file);
  } catch {
    response.writeHead(404).end();
  }
});

async function begin(page, url) {
  page.on('pageerror', (error) => evidence.errors.push({phase: evidence.phase, type: error.name, message: error.message}));
  page.on('requestfailed', (request) => {
    if (request.url().startsWith(url.origin) && request.failure()?.errorText !== 'net::ERR_ABORTED') {
      evidence.errors.push({phase: evidence.phase, type: 'requestfailed', url: request.url(), message: request.failure()?.errorText});
    }
  });
  const response = await page.goto(url.href, {waitUntil: 'domcontentloaded'});
  assert(response?.ok(), url.href);
}

async function startPlayback(frame, url) {
  await frame.locator('.h5p-splash').first().click({timeout: 15_000});
  await frame.waitForFunction(() => H5P.instances[0]?.video?.getDuration() > 0, null, poll);
  const initial = await now(frame);
  await frame.waitForFunction((time) => H5P.instances[0].video.getCurrentTime() > time + 0.4, initial, poll);
  const source = await frame.locator('video').evaluate((video) => ({
    url: video.currentSrc, duration: video.duration, pictureWidth: video.videoWidth,
    currentTime: video.currentTime, width: video.getBoundingClientRect().width, height: video.getBoundingClientRect().height,
    tracks: [...video.textTracks].map((track) => ({label: track.label, language: track.language, mode: track.mode})),
    trackElements: [...video.querySelectorAll('track')].map((track) => ({
      label: track.label, language: track.srclang, readiness: track.readyState,
    })),
  }));
  assert.equal(source.url, new URL(configuration.video.path, url).href);
  assert(Math.abs(source.duration - provenance.totalFrames / provenance.fps) < 0.5);
  assert(source.pictureWidth > 0 && source.width > 0 && source.height > 0);
  assert(source.tracks.some(({label}) => label === 'English') &&
         source.trackElements.some(({label, language}) => label === 'English' && language === 'en'), JSON.stringify(source));
  if (narrated) {
    const cue = configuration.captions.find(({endFrame}) => endFrame / provenance.fps > source.currentTime + 0.9);
    assert(cue, 'Expected a timed English caption during the lecture opening.');
    const witness = await frame.waitForFunction((text) => {
      const video = document.querySelector('video');
      const track = video.querySelector('track[srclang="en"]')?.track;
      if (!video.webkitAudioDecodedByteCount || video.muted || !video.volume || track?.mode !== 'showing') return false;
      const activeCaptions = [...(track.activeCues ?? [])].map((active) => active.text);
      if (!activeCaptions.includes(text)) return false;
      return {decodedAudioBytes: video.webkitAudioDecodedByteCount, volume: video.volume,
              captionAtSeconds: video.currentTime, activeCaptions};
    }, cue.text, poll);
    source.narration = await witness.jsonValue();
  }
  return source;
}

async function resumeIfPaused(frame) {
  if (await frame.locator('video').evaluate((video) => video.paused)) {
    await frame.getByRole('button', {name: /^Play\b/}).first().click();
  }
}

async function seekLead(page, frame, seconds) {
  const transcript = page.locator('.watch__transcript');
  if (!await transcript.evaluate((details) => details.open)) await transcript.locator('summary').click();
  const index = configuration.captions.findLastIndex(({startFrame}) => startFrame / provenance.fps <= seconds);
  assert(index >= 0, 'Expected a transcript timestamp before the checkpoint.');
  await transcript.locator('a').nth(index).click();
  await waitNear(frame, configuration.captions[index].startFrame / provenance.fps);
  await resumeIfPaused(frame);
}

async function waitPaused(frame, cue, timeout = poll.timeout) {
  await frame.waitForFunction((time) => {
    const video = document.querySelector('video');
    return video.paused && Math.abs(video.currentTime - time) < 0.65;
  }, cue, {...poll, timeout});
  const a = await now(frame);
  await sleep(550);
  const b = await now(frame);
  assert(Math.abs(b - a) < 0.16, 'Expected a stable pause at ' + cue + '. Observed ' + a + ' to ' + b);
  return b;
}

async function overlay(frame, title, prompt) {
  const body = frame.getByText(prompt, {exact: true}).first();
  if (!await body.isVisible()) {
    await frame.getByRole('button', {name: 'Multiple Choice', exact: true})
      .filter({hasText: title}).first().click({timeout: 5000});
  }
  await body.waitFor({state: 'visible', timeout: 5000});
}

async function answer(frame, option) {
  await frame.getByText(option, {exact: true}).last().click();
  await frame.getByRole('button', {name: /^Check\b/}).click();
}

async function checkQuestion(page, frame, question, index, mobile) {
  const entry = authored.interactiveVideo.assets.interactions[index];
  const cue = entry.duration.from;
  evidence.phase = question.id + '-prediction';
  await seekLead(page, frame, cue - 2);
  const paused = await waitPaused(frame, cue);
  await overlay(frame, question.title, question.prompt);
  const wrongChoices = question.options.map((_, i) => i).filter((i) => i !== question.answerIndex);
  const wrong = wrongChoices[Number(mobile)];
  await answer(frame, question.options[wrong]);
  await frame.getByText(question.feedback[wrong], {exact: true}).waitFor({state: 'visible', timeout: 5000});
  evidence.phase = question.id + '-review';
  await frame.getByRole('button', {name: question.reviewLabel, exact: true}).click();
  await waitNear(frame, entry.adaptivity.wrong.seekTo, 0.95);
  const review = await now(frame);
  await sleep(500);

  evidence.phase = question.id + '-retry';
  if (mobile) await resumeIfPaused(frame);
  else await seekLead(page, frame, cue - 2);
  const reviewTimeout = Math.ceil((cue - entry.adaptivity.wrong.seekTo + 8) * 1000);
  const returned = await waitPaused(frame, cue, mobile ? Math.max(poll.timeout, reviewTimeout) : poll.timeout);
  await overlay(frame, question.title, question.prompt);
  await answer(frame, question.options[question.answerIndex]);
  await frame.getByText(question.feedback[question.answerIndex], {exact: true}).waitFor({state: 'visible', timeout: 5000});
  evidence.phase = question.id + '-continue';
  await frame.getByRole('button', {name: question.continueLabel, exact: true}).click();
  await waitNear(frame, entry.adaptivity.correct.seekTo, 0.95);
  return {id: question.id, pauseSeconds: paused, reviewSeconds: review, retrySeconds: returned,
          correctAnswer: question.options[question.answerIndex], revealSeconds: await now(frame)};
}

async function checkSummary(page, frame) {
  evidence.phase = 'summary';
  const cue = provenance.summaryFrame / provenance.fps;
  await seekLead(page, frame, cue - 2);
  await frame.getByRole('button', {name: /open summary dialog/i}).first().click();
  const before = await now(frame);
  const groups = authored.interactiveVideo.summary.task.params.summaries;
  for (const [index, group] of groups.entries()) {
    if (!index) {
      await frame.getByText(group.summary[1].replace(/<[^>]+>/g, ''), {exact: true}).click();
      await frame.getByText('Try another statement.', {exact: true}).first().waitFor({state: 'visible'});
    }
    await frame.getByText(group.summary[0].replace(/<[^>]+>/g, ''), {exact: true}).click();
  }
  await frame.getByText('Your result', {exact: true}).first().waitFor({state: 'visible'});
  await frame.getByRole('button', {name: 'Continue', exact: false}).last().click();
  await frame.waitForFunction((time) => H5P.instances[0].video.getCurrentTime() > time + 0.4, before, poll);
  return {groups: groups.length, attemptedWrongAnswer: true, continuedFrom: before, continuedTo: await now(frame)};
}

async function checkDesktopControls(frame) {
  evidence.phase = 'desktop-controls';
  const fullscreen = frame.locator('.h5p-control.h5p-fullscreen');
  await fullscreen.click();
  await frame.waitForFunction(() => Boolean(document.fullscreenElement), null, poll);
  await fullscreen.click();
  await frame.waitForFunction(() => !document.fullscreenElement, null, poll);
  if (narrated) {
    const mute = frame.locator('.h5p-control.h5p-mute');
    await mute.click();
    await frame.waitForFunction(() => document.querySelector('video').muted, null, poll);
    await mute.click();
    await frame.waitForFunction(() => {
      const video = document.querySelector('video');
      return !video.muted && video.volume > 0;
    }, null, poll);
  }
  const captions = frame.locator('.h5p-control.h5p-captions');
  await captions.click();
  await frame.getByText('English', {exact: true}).click();
  await frame.waitForFunction(() => {
    const track = document.querySelector('video track[srclang="en"]');
    return track?.track?.mode === 'showing' && track.readyState === 2 && track.track.cues?.length > 0;
  }, null, poll);
  const cues = await frame.locator('video track[srclang="en"]').evaluate((element) =>
    [...element.track.cues].map(({startTime, endTime, text}) => ({startTime, endTime, text})));
  assert.equal(cues.length, configuration.captions.length);
  for (const [index, cue] of cues.entries()) {
    const expected = configuration.captions[index];
    assert.equal(cue.text, expected.text, 'Caption text differs for cue ' + index);
    assert(Math.abs(cue.startTime - expected.startFrame / provenance.fps) < 0.001,
      'Caption start differs for cue ' + index);
    assert(Math.abs(cue.endTime - expected.endFrame / provenance.fps) < 0.001,
      'Caption end differs for cue ' + index);
  }
  await captions.click();
  await frame.getByText('Off', {exact: true}).click();
  await frame.waitForFunction(() => document.querySelector('video track').track.mode === 'disabled', null, poll);
  return {fullscreenAndReturn: true, selectableEnglishCues: cues.length, cueContentAndTimingMatch: true,
          ...(narrated && {muteAndUnmute: true})};
}

async function checkIntegrated(browser, url, mobile) {
  const label = mobile ? 'phone' : 'desktop';
  const page = await browser.newPage({viewport: mobile ? {width: 390, height: 844} : {width: 1280, height: 880},
                                     hasTouch: mobile, isMobile: mobile});
  page.setDefaultTimeout(8500);
  try {
    evidence.phase = label + '-start';
    await begin(page, url);
    const layout = page.locator('[data-watch-player]');
    await layout.locator('iframe').scrollIntoViewIfNeeded();
    const frameElement = await layout.locator('iframe').elementHandle();
    const frame = await frameElement.contentFrame();
    const source = await startPlayback(frame, url);
    await page.screenshot({path: join(evidencePath, label + '.png')});
    evidence.phase = label + '-chapter';
    const chapter = configuration.chapters[1];
    await layout.getByRole('link', {name: chapter.title, exact: false}).click();
    await waitNear(frame, chapter.startFrame / provenance.fps);
    const chapterSeek = await now(frame);
    const questions = [];
    const result = {label, source, chapterSeek, questions};
    evidence.checks.push(result);
    for (const [index, question] of configuration.questions.entries()) {
      questions.push(await checkQuestion(page, frame, question, index, mobile));
    }
    const summary = await checkSummary(page, frame);
    const geometry = await frameElement.evaluate((node) => ({
      frameHeight: node.getBoundingClientRect().height, frameWidth: node.getBoundingClientRect().width,
      pageWidth: document.documentElement.scrollWidth, viewport: document.documentElement.clientWidth,
    }));
    assert(geometry.pageWidth <= geometry.viewport + 1 && geometry.frameHeight > 100);
    Object.assign(result, {summary, geometry});
  } catch (error) {
    await page.screenshot({path: join(evidencePath, label + '-failure.png')}).catch(() => {});
    const current = page.frames().find((child) => child.url().split('?')[0].endsWith('/h5p/player.html'));
    const diagnostic = await current?.evaluate(() => {
      const video = document.querySelector('video');
      const play = document.querySelector('.h5p-control.h5p-play');
      return {text: document.body.innerText.slice(0, 1400), moment: video?.currentTime, paused: video?.paused,
              state: window.H5P?.instances[0]?.currentState,
              play: play && getComputedStyle(play, '::before').fontFamily,
              tracks: video && [...video.textTracks].map((track) => [track.label, track.mode, track.cues?.length]),
              trackElements: video && [...video.querySelectorAll('track')].map((track) => [
                track.src.slice(0, 90), track.readyState, track.track?.mode, track.track?.cues?.length,
              ]),
              fonts: [...document.fonts].map((font) => [font.family, font.status]),
              buttons: [...document.querySelectorAll('[role="button"]')].filter((node) => node.offsetWidth > 0)
                .map((node) => [node.textContent.trim(), node.getAttribute('aria-label'), node.className])};
    }).catch(() => null);
    if (diagnostic) console.error('Visible H5P state', JSON.stringify(diagnostic));
    throw error;
  } finally {
    await page.close();
  }
}

async function main() {
  mkdirSync(evidencePath, {recursive: true});
  if (local) await new Promise((done) => server.listen(0, '127.0.0.1', done));
  const url = new URL(local ? localPrefix + 'index.html' : target,
                      local ? 'http://127.0.0.1:' + server.address().port : undefined);
  evidence.url = url.href;
  const browser = await chromium.launch({executablePath: chrome, headless: true, args: ['--disable-gpu']});
  try {
    for (const size of [false, true]) await checkIntegrated(browser, url, size);
    evidence.phase = 'standalone';
    const standalone = await browser.newPage({viewport: {width: 980, height: 750}});
    await begin(standalone, new URL(configuration.h5p.player, url));
    const source = await startPlayback(standalone, url);
    evidence.checks.push({label: 'standalone', source, controls: await checkDesktopControls(standalone)});
    await standalone.close();
    assert.equal(evidence.errors.length, 0, JSON.stringify(evidence.errors));
    evidence.status = 'passed';
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  evidence.status = 'failed';
  evidence.failure = String(error);
  console.error(error);
  process.exitCode = 1;
}).finally(() => {
  writeFileSync(join(evidencePath, 'browser-evidence.json'), JSON.stringify(evidence, null, 2) + '\n');
  if (server) server.close();
  console.log(JSON.stringify({status: evidence.status, phase: evidence.phase, checks: evidence.checks.length, errors: evidence.errors}, null, 2));
});
