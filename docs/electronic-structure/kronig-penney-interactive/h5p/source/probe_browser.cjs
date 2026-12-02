// Verify the exported player using an isolated HTTP range server and the verified lecture MP4.
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {createReadStream, mkdirSync, readFileSync, statSync, writeFileSync} = require('node:fs');
const {createServer} = require('node:http');
const {createRequire} = require('node:module');
const {join, resolve} = require('node:path');

const [testInstall, chrome, assets, timelineFile, media, output, siteUrl] = process.argv.slice(2);
if (!output) {
  throw new Error('usage: node probe_browser.cjs <Playwright install> <Chrome> <H5P dir> <timeline> <MP4> <evidence dir> [integrated lesson URL]');
}
const {chromium} = createRequire(join(resolve(testInstall), 'package.json'))('playwright-core');
const authored = JSON.parse(readFileSync(join(assets, 'content.json'), 'utf8'));
const provenance = JSON.parse(readFileSync(join(assets, 'provenance.json'), 'utf8'));
const timelineBytes = readFileSync(timelineFile);
const timeline = JSON.parse(timelineBytes);
const {bookmarks, interactions} = authored.interactiveVideo.assets;
const summary = authored.interactiveVideo.summary.task.params.summaries;
const prefix = 'sif3008-kronig-penney-h5p-';
const sitePrefix = '/SIF3008/docs/electronic-structure/kronig-penney-interactive/';
const integrated = siteUrl && new URL(siteUrl);
if (integrated) assert.equal(integrated.pathname, sitePrefix);
const iframePath = sitePrefix + 'h5p/player.html';
const mediaPath = sitePrefix + provenance.videoPath;
const fixturePath = sitePrefix + 'h5p-fixture.html';
const digest = (bytes) => createHash('sha256').update(bytes).digest('hex');
assert.equal(digest(timelineBytes), provenance.timelineSHA256);
const assetsToServe = {'player.html': 'text/html', 'player-runtime.js': 'text/javascript',
  'player-runtime.css': 'text/css', 'player-bridge.js': 'text/javascript'};
const evidence = {status: 'running', checkedAt: new Date().toISOString(),
  mode: integrated ? 'integrated lesson MP4 playback' : 'isolated native player fixture',
  localVideoSHA256: digest(readFileSync(media)), targetVideoUrl: provenance.videoPublicUrl,
  timelineSHA256: provenance.timelineSHA256, h5pSHA256: provenance.activitySHA256, sitePrefix,
  browserAssetVersion: provenance.browser.assetVersion, checks: [], errors: []};
const poll = {timeout: 15000, polling: 100};
const wait = (ms) => new Promise((done) => setTimeout(done, ms));
const plain = (value) => value.replace(/^<p>|<\/p>$/g, '').replaceAll('&lt;', '<').replaceAll('&gt;', '>')
  .replaceAll('&amp;', '&').replaceAll('&#x27;', "'").replaceAll('&quot;', '"');

function wrapper() {
  const controls = [
    ['Review chapter', bookmarks[2].time],
    ...interactions.map((item, i) => [`Prediction ${i + 1}`, item.duration.from - 0.85]),
    ['Approach the Summary', provenance.summaryFrame / provenance.fps - 0.85],
  ];
  return `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kronig–Penney player QA</title><body style="margin:0"><nav>${controls.map(([label, seconds]) =>
    `<button data-seek="${seconds}">${label}</button>`).join('')}</nav>
<iframe title="Watch &amp; Question" allow="autoplay; fullscreen" allowfullscreen src="${iframePath}"
 style="display:block;width:100%;height:580px;border:0"></iframe>
<script>
const frame = document.querySelector('iframe'); window.messages = [];
document.querySelector('nav').addEventListener('click', event => {
  const button = event.target.closest('button');
  if (button) frame.contentWindow.postMessage({type:'${prefix}seek',seconds:Number(button.dataset.seek),play:true}, location.origin);
});
window.addEventListener('message', event => {
  if (event.source !== frame.contentWindow || event.origin !== location.origin) return;
  window.messages.push(event.data);
  if (event.data.type === '${prefix}size') frame.style.height = event.data.height + 'px';
});
</script></body></html>`;
}

function sendMedia(request, response) {
  const total = statSync(media).size;
  const match = /^bytes=(\d+)-(\d*)$/.exec(request.headers.range ?? '');
  const start = match ? Number(match[1]) : 0;
  const end = match?.[2] ? Math.min(total - 1, Number(match[2])) : total - 1;
  if (start > end || (request.headers.range && !match)) {
    response.writeHead(416, {'Content-Range': `bytes */${total}`}).end();
    return;
  }
  response.writeHead(match ? 206 : 200, {'Content-Type': 'video/mp4', 'Accept-Ranges': 'bytes',
    'Content-Length': end - start + 1, ...(match ? {'Content-Range': `bytes ${start}-${end}/${total}`} : {})});
  if (request.method === 'HEAD') response.end();
  else {
    const stream = createReadStream(media, {start, end});
    response.on('close', () => stream.destroy());
    stream.on('error', () => response.destroy());
    stream.pipe(response);
  }
}

const server = createServer((request, response) => {
  const path = new URL(request.url, 'http://127.0.0.1').pathname;
  const filename = path.slice((sitePrefix + 'h5p/').length);
  if (path === mediaPath) sendMedia(request, response);
  else if (path === fixturePath) response.writeHead(200, {'Content-Type': 'text/html; charset=utf-8'}).end(wrapper());
  else if (path.startsWith(sitePrefix + 'h5p/') && Object.hasOwn(assetsToServe, filename)) {
    response.writeHead(200, {'Content-Type': assetsToServe[filename] + '; charset=utf-8'})
      .end(readFileSync(join(assets, filename)));
  } else if (path === '/favicon.ico') response.writeHead(204).end();
  else response.writeHead(404).end();
});

const now = (frame) => frame.locator('video').evaluate((v) => v.currentTime);
const waitNear = (frame, target, tolerance = 0.75) => frame.waitForFunction(
  ([seconds, range]) => Math.abs(document.querySelector('video').currentTime - seconds) < range,
  [target, tolerance], poll);

function recordEvents(page, base, label, phase) {
  page.on('pageerror', (error) => evidence.errors.push({label, phase: phase(), name: error.name, message: error.message}));
  page.on('requestfailed', (request) => {
    if (request.url().startsWith(base) && request.failure()?.errorText !== 'net::ERR_ABORTED') {
      evidence.errors.push({label, phase: phase(), name: 'requestfailed', message: request.failure()?.errorText, url: request.url()});
    }
  });
  page.on('response', (response) => {
    if (response.url().startsWith(base) && response.status() >= 400) {
      evidence.errors.push({label, phase: phase(), name: 'response', message: String(response.status()), url: response.url()});
    }
  });
}

async function start(frame, base) {
  await frame.locator('.h5p-splash').first().click();
  await frame.waitForFunction(() => document.querySelector('video')?.videoWidth > 0, null, poll);
  const initial = await now(frame);
  await frame.waitForFunction((start) => {
    const video = document.querySelector('video');
    return video.currentTime > start + 0.35 && video.webkitAudioDecodedByteCount > 0 && !video.muted && video.volume > 0;
  }, initial, poll);
  const source = await frame.locator('video').evaluate((video) => {
    const rect = video.getBoundingClientRect();
    return {url: video.currentSrc, duration: video.duration, seconds: video.currentTime,
      pictureWidth: video.videoWidth, pictureHeight: video.videoHeight, videoWidth: rect.width, videoHeight: rect.height,
      audioBytesDecoded: video.webkitAudioDecodedByteCount, volume: video.volume};
  });
  assert.equal(source.url, base + mediaPath);
  assert(Math.abs(source.duration - provenance.totalFrames / provenance.fps) < 0.02);
  assert(source.videoWidth > 100 && source.videoHeight > 55 && source.pictureWidth === timeline.width
    && source.pictureHeight === timeline.height);
  return source;
}

async function checkCaptions(frame) {
  const control = frame.locator('.h5p-control.h5p-captions');
  async function openCaptionMenu() {
    if (await control.isVisible()) await control.click();
    else {
      await frame.getByRole('button', {name: 'More player options', exact: true}).click();
      await frame.getByRole('menuitem', {name: /Captions$/}).click();
    }
  }
  await openCaptionMenu();
  await frame.getByText('English', {exact: true}).click();
  const loaded = await frame.waitForFunction(() => {
    const video = document.querySelector('video');
    const element = video.querySelector('track[srclang="en"]');
    const track = element?.track;
    return element?.readyState === 2 && track.mode === 'showing' && track.activeCues?.length &&
      {seconds: video.currentTime, activeText: [...track.activeCues].map((cue) => cue.text)};
  }, null, poll);
  const active = await loaded.jsonValue();
  const cues = await frame.locator('video track[srclang="en"]').evaluate((element) =>
    [...element.track.cues].map(({startTime, endTime, text}) => ({startTime, endTime, text})));
  assert.equal(cues.length, timeline.captions.length);
  for (const [index, cue] of cues.entries()) {
    const expected = timeline.captions[index];
    assert.equal(cue.text, expected.text);
    assert(Math.abs(cue.startTime - expected.startFrame / provenance.fps) < 0.001);
    assert(Math.abs(cue.endTime - expected.endFrame / provenance.fps) < 0.001);
  }
  assert(cues.some((cue) => cue.startTime <= active.seconds && active.seconds <= cue.endTime && active.activeText.includes(cue.text)));
  await openCaptionMenu();
  await frame.getByText('Off', {exact: true}).click();
  await frame.waitForFunction(() => document.querySelector('video track[srclang="en"]').track.mode === 'disabled', null, poll);
  return {cueCount: cues.length, cueTextAndTimesMatch: true, active, offRestored: true};
}

async function waitPaused(frame, cue) {
  await frame.waitForFunction((time) => {
    const video = document.querySelector('video');
    return video.paused && video.currentTime >= time - 0.08 && video.currentTime < time + 0.75;
  }, cue, poll);
  const first = await now(frame);
  await wait(600);
  const after = await now(frame);
  assert(Math.abs(first - after) < 0.12, 'The learner checkpoint must pause on a stable frame.');
  return after;
}

async function moveBeforeCue(page, frame, label, cue) {
  if (!integrated && page !== frame) {
    await page.getByRole('button', {name: label, exact: true}).click();
    return;
  }
  const slider = frame.locator('.h5p-slider .ui-slider');
  const range = await slider.boundingBox();
  assert(range?.width > 30, 'The native player must expose a usable timeline slider.');
  const duration = await frame.locator('video').evaluate((video) => video.duration);
  // The slider has limited pixel resolution on phones. Leave time to cross the real cue.
  const lead = cue - 3;
  await slider.click({position: {x: range.width * lead / duration, y: range.height / 2}});
  await frame.waitForFunction(([min, max]) => {
    const seconds = document.querySelector('video').currentTime;
    return seconds > min && seconds < max;
  }, [cue - 6, cue - 0.2], poll);
  if (await frame.locator('video').evaluate((video) => video.paused)) {
    await frame.getByRole('button', {name: /^Play\b/}).first().click();
  }
}

async function openOverlay(frame, entry) {
  const prompt = frame.getByText(plain(entry.action.params.question), {exact: true}).first();
  if (!await prompt.isVisible()) {
    await frame.getByRole('button', {name: 'Multiple Choice', exact: true})
      .filter({hasText: entry.action.metadata.title}).first().click();
  }
  await prompt.waitFor({state: 'visible'});
}

async function answer(frame, answer) {
  await frame.getByText(plain(answer.text), {exact: true}).last().click();
  await frame.getByRole('button', {name: /^Check\b/}).click();
  await frame.getByText(plain(answer.tipsAndFeedback.chosenFeedback), {exact: true}).waitFor({state: 'visible'});
}

async function checkQuestion(page, frame, index, mobile, setPhase) {
  const entry = interactions[index];
  const question = timeline.questions[index];
  const expected = entry.duration.from;
  const wrongChoices = entry.action.params.answers.filter((choice) => !choice.correct);
  const wrong = wrongChoices.at(mobile ? -1 : 0);
  setPhase(question.id + '-approach');
  await moveBeforeCue(page, frame, `Prediction ${index + 1}`, expected);
  const firstPause = await waitPaused(frame, expected);
  await openOverlay(frame, entry);
  await page.screenshot({path: join(output, `${mobile ? 'phone' : 'desktop'}-${question.id}.png`)});
  await answer(frame, wrong);
  setPhase(question.id + '-review');
  await frame.getByRole('button', {name: entry.adaptivity.wrong.seekLabel, exact: true}).click();
  await waitNear(frame, entry.adaptivity.wrong.seekTo);
  const review = await now(frame);
  await wait(500);
  setPhase(question.id + '-retry');
  await moveBeforeCue(page, frame, `Prediction ${index + 1}`, expected);
  const retryPause = await waitPaused(frame, expected);
  await openOverlay(frame, entry);
  const correct = entry.action.params.answers.find((choice) => choice.correct);
  await answer(frame, correct);
  const score = await frame.getByText('1/1', {exact: true}).first().innerText();
  assert.equal(score.trim(), '1/1');
  setPhase(question.id + '-reveal');
  await frame.getByRole('button', {name: entry.adaptivity.correct.seekLabel, exact: true}).click();
  await waitNear(frame, entry.adaptivity.correct.seekTo);
  return {id: question.id, expected, firstPause, wrongAnswer: plain(wrong.text),
    wrongFeedback: plain(wrong.tipsAndFeedback.chosenFeedback), review, retryPause, score, reveal: await now(frame)};
}

async function checkSummary(page, frame, label) {
  const cue = provenance.summaryFrame / provenance.fps;
  let exitedFullscreenBeforeChapter = false;
  if (integrated) {
    const exitFullscreen = frame.getByRole('button', {name: 'Exit fullscreen', exact: true});
    if (await exitFullscreen.isVisible()) {
      await exitFullscreen.click();
      await frame.waitForFunction(() => !document.fullscreenElement, null, poll);
      await exitFullscreen.waitFor({state: 'hidden'});
      exitedFullscreenBeforeChapter = true;
    }
    const chapter = bookmarks.find(({time}) => Math.abs(time - cue) < 0.001);
    assert(chapter, 'The compiled lesson must expose the Summary as a lab handoff chapter.');
    await page.locator('#lecture-chapters').getByRole('button', {name: new RegExp(chapter.label)}).click();
    await waitNear(frame, cue);
  } else await moveBeforeCue(page, frame, 'Approach the Summary', cue);
  const launcher = frame.getByRole('button', {name: 'Open summary dialog', exact: true});
  await launcher.waitFor({state: 'visible'});
  const trigger = await now(frame);
  assert(Math.abs(trigger - cue) < 1.25);
  await launcher.click();
  await frame.getByText('Select the correct statement', {exact: false}).first().waitFor({state: 'visible'});
  const paused = await now(frame);
  await wait(500);
  assert(Math.abs(await now(frame) - paused) < 0.12);
  for (const [index, group] of summary.entries()) {
    if (!index) {
      await frame.getByText(plain(group.summary[1]), {exact: true}).click();
      await frame.getByText('Wrong answers: 1', {exact: true}).first().waitFor({state: 'visible'});
    }
    await frame.getByText(plain(group.summary[0]), {exact: true}).click();
  }
  await frame.getByText('Your result', {exact: true}).first().waitFor({state: 'visible'});
  await page.screenshot({path: join(output, label + '-summary.png')});
  await frame.getByRole('button', {name: 'Continue', exact: false}).last().click();
  await frame.waitForFunction((time) => document.querySelector('video').currentTime > time + 0.4, paused, poll);
  return {groups: summary.length, wrongCountObserved: 1, trigger, paused, continuedTo: await now(frame),
    exitedFullscreenBeforeChapter};
}

async function checkFullscreen(frame) {
  const toggle = frame.locator('.h5p-control.h5p-fullscreen');
  await toggle.click();
  await frame.waitForFunction(() => Boolean(document.fullscreenElement), null, poll);
  await toggle.click();
  await frame.waitForFunction(() => !document.fullscreenElement, null, poll);
  return true;
}

async function checkEmbedded(browser, base, mobile) {
  const label = mobile ? 'phone' : 'desktop';
  const viewport = mobile ? {width: 390, height: 844} : {width: 1280, height: 880};
  const page = await browser.newPage({viewport, hasTouch: mobile, isMobile: mobile});
  page.setDefaultTimeout(7500);
  let phase = 'startup';
  recordEvents(page, base, label, () => phase);
  try {
    const target = integrated ? integrated.href : base + fixturePath;
    assert((await page.goto(target, {waitUntil: 'domcontentloaded'})).ok());
    const holder = page.locator(integrated ? '#lecture-player' : 'iframe');
    await holder.scrollIntoViewIfNeeded();
    if (!integrated) {
      await page.waitForFunction((ready) => window.messages.some(({type}) => type === ready), prefix + 'ready', poll);
    }
    await page.waitForFunction((path) => [...document.querySelectorAll('iframe')].some((frame) =>
      frame.src && new URL(frame.src).pathname === path), iframePath, poll);
    const handle = await holder.elementHandle();
    const frame = await handle.contentFrame();
    assert(frame);
    const source = await start(frame, base);
    phase = 'captions';
    const captions = await checkCaptions(frame);
    phase = 'chapter';
    if (integrated) {
      await page.locator('#lecture-chapters').getByRole('button', {name: new RegExp(bookmarks[2].label)}).click();
    } else await page.getByRole('button', {name: 'Review chapter'}).click();
    await waitNear(frame, bookmarks[2].time);
    const chapterSeek = await now(frame);
    const checks = [];
    for (const [index] of interactions.entries()) {
      const result = await checkQuestion(page, frame, index, mobile, (value) => {phase = value;});
      checks.push(result);
      console.log(label, JSON.stringify(result));
    }
    phase = 'summary';
    const summaryResult = await checkSummary(page, frame, label);
    phase = 'fullscreen';
    const fullscreen = await checkFullscreen(frame);
    const layout = await page.evaluate((fullSite) => {
      const rect = document.querySelector('iframe').getBoundingClientRect();
      return {windowWidth: innerWidth, scrollWidth: document.documentElement.scrollWidth,
        frameWidth: rect.width, frameHeight: rect.height,
        sizeReports: fullSite ? null : messages.filter(({type}) => typeof type === 'string' && type.endsWith('-size')).length};
    }, Boolean(integrated));
    assert(layout.scrollWidth <= layout.windowWidth + 1 && layout.frameHeight > 100
      && layout.frameWidth > 100 && (integrated || layout.sizeReports > 0));
    evidence.checks.push({label, viewport, source, captions, chapterSeek, questions: checks, summary: summaryResult, fullscreen, layout});
  } catch (error) {
    await page.screenshot({path: join(output, label + '-failure.png')}).catch(() => {});
    const frame = page.frames().find((child) => child.url().split('?')[0] === base + iframePath);
    const state = await frame?.evaluate(() => {
      const video = document.querySelector('video');
      return {text: document.body.innerText.slice(0, 1500), time: video?.currentTime, paused: video?.paused,
        buttons: [...document.querySelectorAll('button,[role=button]')].filter((element) => element.offsetWidth > 0)
          .map((element) => [element.textContent.trim(), element.getAttribute('aria-label'), element.className])};
    }).catch(() => null);
    console.error(label, phase, state);
    throw error;
  } finally {
    await page.close();
  }
}

async function checkStandalone(browser, base) {
  const page = await browser.newPage({viewport: {width: 950, height: 750}});
  recordEvents(page, base, 'standalone', () => 'standalone');
  try {
    assert((await page.goto(base + iframePath, {waitUntil: 'domcontentloaded'})).ok());
    const source = await start(page, base);
    const captions = await checkCaptions(page);
    const first = interactions[0];
    await moveBeforeCue(page, page, 'Prediction 1', first.duration.from);
    const timedPause = await waitPaused(page, first.duration.from);
    await openOverlay(page, first);
    await answer(page, first.action.params.answers.find((choice) => choice.correct));
    await page.screenshot({path: join(output, 'standalone.png')});
    evidence.checks.push({label: 'standalone', source, captions, timedPause});
  } finally {
    await page.close();
  }
}

async function main() {
  mkdirSync(output, {recursive: true});
  if (!integrated) await new Promise((done) => server.listen(0, '127.0.0.1', done));
  const base = integrated?.origin ?? `http://127.0.0.1:${server.address().port}`;
  if (integrated) {
    evidence.integratedUrl = integrated.href;
    const mediaResponse = await fetch(base + mediaPath);
    assert.equal(mediaResponse.status, 200);
    assert.match(mediaResponse.headers.get('content-type') ?? '', /^video\/mp4\b/);
    evidence.servedVideoSHA256 = digest(Buffer.from(await mediaResponse.arrayBuffer()));
    assert.equal(evidence.servedVideoSHA256, evidence.localVideoSHA256);
  } else evidence.localFixtureUrl = base + fixturePath;
  const browser = await chromium.launch({executablePath: chrome, headless: true});
  evidence.chromium = browser.version();
  try {
    await checkEmbedded(browser, base, false);
    await checkEmbedded(browser, base, true);
    await checkStandalone(browser, base);
    const tolerated = evidence.errors.filter(({phase, name, message}) => /-review$/.test(phase) && name === 'AbortError'
      && message.startsWith('The play() request was interrupted by a call to pause()'));
    assert(evidence.errors.length === tolerated.length && tolerated.length <= 4, JSON.stringify(evidence.errors));
    evidence.knownNonFatalReviewInterruptions = tolerated.length;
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
  const report = integrated ? 'integrated-browser-evidence.json' : 'local-browser-evidence.json';
  writeFileSync(join(output, report), JSON.stringify(evidence, null, 2) + '\n');
  if (server.listening) server.close();
});
