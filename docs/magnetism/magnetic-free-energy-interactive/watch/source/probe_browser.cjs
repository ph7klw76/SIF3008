// Exercise the real native player through its browser controls.
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {createReadStream, mkdirSync, readFileSync, statSync, writeFileSync} = require('node:fs');
const {createServer} = require('node:http');
const {createRequire} = require('node:module');
const {extname, join, resolve, sep} = require('node:path');

const [playwright, chrome, watch, output, target, video, localLesson] = process.argv.slice(2);
if (!target || (target === 'local' && !video)) {
  throw new Error('Usage: node probe_browser.cjs <Playwright install> <Chrome> <watch export> <evidence> <local|lesson URL> [local MP4] [local lesson directory]');
}
const {chromium} = createRequire(join(resolve(playwright), 'package.json'))('playwright-core');
const local = target === 'local';
const lessonPrefix = '/SIF3008/docs/magnetism/magnetic-free-energy-interactive/';
const watchPrefix = lessonPrefix + 'watch/';
const bridgePrefix = 'sif3008-magnetic-h5p-';
const localMediaPath = lessonPrefix + 'media/magnetic-free-energy-and-landau-lifshitz.mp4';
const watchDir = resolve(watch);
const evidencePath = resolve(output);
const config = JSON.parse(readFileSync(join(watchDir, 'timeline-derived.json'), 'utf8'));
const authored = JSON.parse(readFileSync(join(watchDir, 'content.json'), 'utf8')).interactiveVideo;
const practice = JSON.parse(readFileSync(join(watchDir, 'practice-content.json'), 'utf8'));
const provenance = JSON.parse(readFileSync(join(watchDir, 'provenance.json'), 'utf8'));
const evidence = {status: 'started', mode: local ? 'native MP4' : config.video.mime,
  context: local && !localLesson ? 'isolated browser fixture' : 'integrated lesson',
  time: new Date().toISOString(), checks: [], errors: [],
  viewports: {desktop: [1280,880], phone: [390,844]},
  exportSHA256: provenance.browserExport.sha256};
const expectedCaptionCount = readFileSync(join(watchDir, 'captions.vtt'), 'utf8').match(/ --> /g).length;
const poll = {timeout: 19_000, polling: 100};
const sleep = (ms) => new Promise((done) => setTimeout(done, ms));
const now = (frame) => frame.evaluate(() => H5P.instances[0].video.getCurrentTime());
const strip = (html) => html.replace(/^<p>|<\/p>$/g, '').replaceAll('&amp;', '&').replaceAll('&lt;', '<')
  .replaceAll('&gt;', '>').replaceAll('&#x27;', "'").replaceAll('&quot;', '"');
const mime = {'.css': 'text/css', '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json',
  '.mp4': 'video/mp4', '.vtt': 'text/vtt', '.srt': 'text/plain', '.h5p': 'application/zip', '.webp': 'image/webp'};

function wrapper() {
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>H5P QA fixture</title></head>
<body style="margin:0"><nav>${config.chapters.map((chapter) => `<button data-watch-chapter="${chapter.id}" data-t="${chapter.seconds}">${chapter.title}</button>`).join('')}</nav>
<iframe title="Watch &amp; Question" allow="autoplay; fullscreen; encrypted-media" allowfullscreen
  src="${watchPrefix}player.html" style="display:block;width:100%;height:450px;border:0"></iframe>
<script>
const frame=document.querySelector('iframe');
document.addEventListener('click',event=>{
  if(event.target.dataset.t)frame.contentWindow.postMessage({type:'${bridgePrefix}seek',seconds:Number(event.target.dataset.t),play:true},location.origin);
});
window.addEventListener('message',event=>{
  if(event.source===frame.contentWindow&&event.origin===location.origin&&event.data.type==='${bridgePrefix}size') {
    frame.style.height=event.data.height+'px';
  }
});
</script></body></html>`;
}

function sendFile(request, response, path) {
  const size = statSync(path).size;
  const range = /^bytes=(\d+)-(\d*)$/.exec(request.headers.range ?? '');
  const start = range ? Number(range[1]) : 0;
  const end = range?.[2] ? Math.min(size - 1, Number(range[2])) : size - 1;
  if (start > end || end >= size) return response.writeHead(416, {'Content-Range': `bytes */${size}`}).end();
  const headers = {'Content-Type': mime[extname(path)] ?? 'application/octet-stream',
    'Accept-Ranges': 'bytes', 'Content-Length': end - start + 1};
  if (range) headers['Content-Range'] = `bytes ${start}-${end}/${size}`;
  response.writeHead(range ? 206 : 200, headers);
  if (request.method === 'HEAD') return response.end();
  const stream = createReadStream(path, {start, end});
  response.on('close', () => stream.destroy());
  stream.on('error', () => response.destroy());
  stream.pipe(response);
}

const server = local && createServer((request, response) => {
  const path = new URL(request.url, 'http://127.0.0.1').pathname;
  try {
    if (path === lessonPrefix && !localLesson) {
      return response.writeHead(200, {'Content-Type': 'text/html; charset=utf-8'}).end(wrapper());
    }
    if (path === localMediaPath) return sendFile(request, response, resolve(video));
    const base = path.startsWith(watchPrefix) ? watchDir : localLesson && path.startsWith(lessonPrefix) ? resolve(localLesson) : null;
    if (!base) return response.writeHead(404).end();
    const relative = decodeURIComponent(path.slice(base === watchDir ? watchPrefix.length : lessonPrefix.length)) || 'index.html';
    const file = resolve(base, relative);
    if (!file.startsWith(base + sep)) return response.writeHead(404).end();
    sendFile(request, response, file);
  } catch {
    response.writeHead(404).end();
  }
});

async function begin(page, url, label) {
  page.on('pageerror', (error) => evidence.errors.push({label, phase: evidence.phase, type: error.name, message: error.message}));
  page.on('request', (request) => {
    const method = request.method();
    if (request.url().startsWith(url.origin + '/') && !['GET', 'HEAD', 'OPTIONS'].includes(method)) {
      evidence.errors.push({label, phase: evidence.phase, type: 'unexpected-write', method, url: request.url()});
    }
  });
  page.on('requestfailed', (request) => {
    const error = request.failure()?.errorText;
    if (request.url().startsWith(url.origin) && error !== 'net::ERR_ABORTED') {
      evidence.errors.push({label, phase: evidence.phase, type: 'requestfailed', url: request.url(), error});
    }
  });
  page.on('response', (response) => {
    if (response.url().startsWith(url.origin) && response.status() >= 400 && !response.url().endsWith('/favicon.ico')) {
      evidence.errors.push({label, phase: evidence.phase, type: 'http', url: response.url(), status: response.status()});
    }
  });
  assert((await page.goto(url.href, {waitUntil: 'domcontentloaded'}))?.ok());
}

async function startPlayback(frame, lessonURL) {
  await frame.locator('.h5p-splash').first().click();
  await frame.waitForFunction(() => H5P.instances[0]?.video?.getDuration() > 0, null, poll);
  const initial = await now(frame);
  await frame.waitForFunction((t) => H5P.instances[0].video.getCurrentTime() > t + 0.35, initial, poll);
  const source = await frame.evaluate(() => {
    const video = document.querySelector('video');
    const youtube = document.querySelector('iframe[src*="/embed/"]');
    const box = (video ?? youtube)?.getBoundingClientRect();
    return {url: video?.currentSrc ?? youtube?.src, duration: H5P.instances[0].video.getDuration(),
      current: H5P.instances[0].video.getCurrentTime(), width: box?.width, height: box?.height,
      nativePictureWidth: video?.videoWidth,
      trackLanguages: [...(video?.querySelectorAll('track') ?? [])].map((track) => track.srclang)};
  });
  assert(source.width > 200 && source.height > 100, JSON.stringify(source));
  assert(Math.abs(source.duration - config.totalFrames / config.fps) < 1);
  if (config.video.mime === 'video/YouTube') {
    const id = new URL(config.video.path).searchParams.get('v');
    assert.equal(new URL(source.url).pathname, '/embed/' + id);
  } else {
    assert.equal(source.url, local ? new URL(localMediaPath, lessonURL).href : config.video.path);
    assert(source.nativePictureWidth > 0);
    assert(source.trackLanguages.includes('en'), 'Expected the native English caption track.');
    const caption = await frame.waitForFunction(() => {
      const video = document.querySelector('video');
      const element = video.querySelector('track[srclang=en]');
      return element?.readyState === 2 && element.track.cues?.length ? {
        cueCount: element.track.cues.length, mode: element.track.mode,
        firstCue: element.track.cues[0].text, audioBytes: video.webkitAudioDecodedByteCount,
      } : false;
    }, null, poll);
    source.caption = await caption.jsonValue();
    assert.equal(source.caption.cueCount, expectedCaptionCount);
  }
  return source;
}

const waitNear = (frame, seconds, tolerance = 0.8) => frame.waitForFunction(
  ([value, radius]) => Math.abs(H5P.instances[0].video.getCurrentTime() - value) < radius, [seconds, tolerance], poll);

async function seekLead(page, frame, seconds) {
  const exact = page.locator('[data-watch-seek]').filter({visible: true});
  const time = await exact.evaluateAll((buttons, goal) => {
    const options = buttons.map((button) => Number(button.dataset.watchSeek))
      .filter((value) => value <= goal && value >= goal - 3);
    return options.length ? Math.max(...options) : null;
  }, seconds);
  if (time !== null) {
    await page.locator(`[data-watch-seek="${time}"]`).first().click();
  } else {
    // Use the parent's actual message interface to set up a natural crossing of the cue.
    await page.locator('iframe[src*="watch/player.html"]').evaluate((element, {seconds, type}) => {
      element.contentWindow.postMessage({type, seconds, play: true}, location.origin);
    }, {seconds, type: bridgePrefix + 'seek'});
  }
  await waitNear(frame, time ?? seconds);
  const paused = await frame.evaluate(() => document.querySelector('video')?.paused
    ?? H5P.instances[0].currentState !== H5P.Video.PLAYING);
  if (paused) await frame.getByRole('button', {name: /^Play\b/}).first().click();
}

async function waitPaused(frame, cue) {
  await frame.waitForFunction((target) => {
    const player = H5P.instances[0];
    const video = document.querySelector('video');
    const time = player.video.getCurrentTime();
    return Math.abs(time - target) < 0.8 && (video?.paused ?? player.currentState !== H5P.Video.PLAYING);
  }, cue, poll);
  const first = await now(frame);
  await sleep(650);
  const last = await now(frame);
  assert(Math.abs(last - first) < 0.16, `Expected pause at ${cue}, observed ${first} to ${last}`);
  return last;
}

async function openOverlay(frame, question) {
  const prompt = frame.getByText(question.prompt, {exact: true}).first();
  if (!await prompt.isVisible()) {
    await frame.getByRole('button', {name: 'Multiple Choice', exact: true})
      .filter({hasText: question.title}).first().click({timeout: 6000});
  }
  await prompt.waitFor({state: 'visible', timeout: 6000});
}

async function answer(frame, option) {
  await frame.getByText(option, {exact: true}).last().click();
  await frame.getByRole('button', {name: 'Check your selection and read the feedback.', exact: true}).click();
}

async function checkQuestion(page, frame, question, index, mobile) {
  const part = authored.assets.interactions[index];
  evidence.phase = question.id + '-predict';
  await seekLead(page, frame, question.seconds - 1.1);
  const paused = await waitPaused(frame, question.seconds);
  await openOverlay(frame, question);
  const label = mobile ? 'phone' : 'desktop';
  const wrongIndex = question.options.map((_, i) => i).filter((i) => i !== question.answerIndex)[Number(mobile)];
  await answer(frame, question.options[wrongIndex]);
  await frame.getByText(question.feedback[wrongIndex], {exact: true}).waitFor({state: 'visible', timeout: 6000});
  await page.screenshot({path: join(evidencePath, `${label}-${question.id}.png`)});
  evidence.phase = question.id + '-review';
  await frame.getByRole('button', {name: part.adaptivity.wrong.seekLabel, exact: true}).click();
  await waitNear(frame, question.reviewSeconds, 0.95);
  const reviewed = await now(frame);
  await sleep(500);
  evidence.phase = question.id + '-retry';
  await seekLead(page, frame, question.seconds - 1.1);
  const returned = await waitPaused(frame, question.seconds);
  await openOverlay(frame, question);
  await answer(frame, question.options[question.answerIndex]);
  await frame.getByText(question.feedback[question.answerIndex], {exact: true}).waitFor({state: 'visible', timeout: 6000});
  const scored = await frame.evaluate(() => H5P.instances[0].getScore());
  assert(scored >= index + 1, `Expected ${index + 1} recorded correct answers, observed ${scored}.`);
  evidence.phase = question.id + '-continue';
  await frame.getByRole('button', {name: part.adaptivity.correct.seekLabel, exact: true}).click();
  await waitNear(frame, question.revealSeconds, 0.95);
  return {id: question.id, paused, reviewed, returned, scored, reveal: await now(frame), wrongIndex};
}

async function checkSummary(page, frame, label) {
  evidence.phase = 'summary';
  await seekLead(page, frame, config.summarySeconds - 1.1);
  const launcher = frame.getByRole('button', {name: 'Open summary dialog', exact: true});
  await launcher.click();
  await frame.getByText('Select the correct statement', {exact: false}).first().waitFor({state: 'visible'});
  const paused = await now(frame);
  await sleep(550);
  assert(Math.abs(await now(frame) - paused) < 0.16);
  for (const [index, group] of authored.summary.task.params.summaries.entries()) {
    if (index === 0) {
      await frame.getByText(strip(group.summary[1]), {exact: true}).click();
      await frame.getByText('Try another statement.', {exact: true}).first().waitFor({state: 'visible'});
    }
    await frame.getByText(strip(group.summary[0]), {exact: true}).click();
  }
  await frame.getByText('Your result', {exact: true}).first().waitFor({state: 'visible'});
  await frame.getByText('Wrong answers: 1', {exact: true}).first().waitFor({state: 'visible'});
  await page.screenshot({path: join(evidencePath, label + '-summary.png')});
  await frame.getByRole('button', {name: 'Continue', exact: false}).last().click();
  await frame.waitForFunction((t) => H5P.instances[0].video.getCurrentTime() > t + 0.5, paused, poll);
  return {paused, groups: authored.summary.task.params.summaries.length, wrongCountObserved: 1, continuedTo: await now(frame)};
}

async function checkFrame(browser, url, mobile) {
  const label = mobile ? 'phone' : 'desktop';
  const page = await browser.newPage({viewport: mobile ? {width: 390, height: 844} : {width: 1280, height: 880},
    hasTouch: mobile, isMobile: mobile});
  page.setDefaultTimeout(9000);
  let frame;
  try {
    evidence.phase = 'startup';
    await begin(page, url, label);
    const iframe = page.locator('iframe[src*="watch/player.html"]');
    await iframe.scrollIntoViewIfNeeded();
    if (!local || localLesson) {
      const direct = await page.locator('#watch-direct').evaluate((link) => link.href);
      assert.ok([config.video.path, new URL(localMediaPath, url).href].includes(direct),
        `Unexpected direct lecture URL: ${direct}`);
    }
    frame = await (await iframe.elementHandle()).contentFrame();
    assert(frame);
    const source = await startPlayback(frame, url);
    const chapter = config.chapters[1];
    evidence.phase = 'chapter';
    await page.locator(`[data-watch-chapter="${chapter.id}"]`).click();
    await waitNear(frame, chapter.seconds, 0.95);
    const chapterAt = await now(frame);
    const result = {label, source, chapterAt, questions: []};
    evidence.checks.push(result);
    for (const [index, question] of config.questions.entries()) {
      result.questions.push(await checkQuestion(page, frame, question, index, mobile));
      console.log(label, JSON.stringify(result.questions.at(-1)));
    }
    result.summary = await checkSummary(page, frame, label);
    evidence.phase = 'fullscreen';
    const fullscreen = frame.locator('.h5p-control.h5p-fullscreen');
    await fullscreen.click();
    await frame.waitForFunction(() => !!document.fullscreenElement || !!H5P.isFullscreen, null, poll);
    await fullscreen.click();
    await frame.waitForFunction(() => !document.fullscreenElement && !H5P.isFullscreen, null, poll);
    result.fullscreen = true;
    const geometry = await iframe.evaluate((element) => ({
      viewport: innerWidth, document: document.documentElement.scrollWidth,
      width: element.getBoundingClientRect().width, height: element.getBoundingClientRect().height,
    }));
    assert(geometry.document <= geometry.viewport + 1 && geometry.width > 200 && geometry.height > 100, JSON.stringify(geometry));
    result.geometry = geometry;
  } catch (error) {
    await page.screenshot({path: join(evidencePath, label + '-error.png')}).catch(() => {});
    const debug = await frame?.evaluate(() => ({
      time: window.H5P?.instances?.[0]?.video?.getCurrentTime(),
      body: document.body.innerText.slice(0, 2000),
      buttons: [...document.querySelectorAll('button,[role=button]')].filter((e) => e.offsetWidth)
        .map((e) => [e.textContent.trim(), e.getAttribute('aria-label'), e.className]),
      media: [...document.querySelectorAll('video')].map((v) => ({src: v.currentSrc, code: v.error?.code})),
    })).catch(() => null);
    if (debug) console.log(label, JSON.stringify(debug));
    throw error;
  } finally {
    await page.close();
  }
}

async function checkQueuedStart(browser, url) {
  const page = await browser.newPage({viewport: {width: 1280, height: 880}});
  const chapter = config.chapters[1];
  let releaseRuntime;
  const runtime = new Promise((done) => { releaseRuntime = done; });
  await page.route('**/watch/player-runtime.js', async (route) => {
    await runtime;
    await route.continue();
  });
  try {
    evidence.phase = 'queued-chapter';
    await begin(page, url, 'queued-chapter');
    await page.locator(`[data-watch-chapter="${chapter.id}"]`).click();
    assert.match(await page.locator('#watch-status').textContent(), /Loading the player/);
    releaseRuntime();
    const iframe = page.locator('iframe[src*="watch/player.html"]');
    await iframe.scrollIntoViewIfNeeded();
    const frame = await (await iframe.elementHandle()).contentFrame();
    await frame.waitForFunction(() => window.H5P?.instances?.[0]?.video?.getDuration() > 0, null, poll);
    await waitNear(frame, chapter.seconds, 1.45);
    const queued = await now(frame);
    assert(Math.abs(queued - chapter.seconds) < 1.5, `The initial chapter seek landed at ${queued}.`);
    const splash = frame.locator('.h5p-splash').first();
    if (await splash.isVisible()) await splash.click();
    await frame.waitForFunction((start) => H5P.instances[0].video.getCurrentTime() > start + 0.35, queued, poll);
    return {label: 'queued-chapter', chapter: chapter.id, requested: chapter.seconds, landed: queued, playedTo: await now(frame)};
  } finally {
    releaseRuntime();
    await page.close();
  }
}

async function checkPractice(browser, lessonURL, mobile) {
  const label = mobile ? 'standalone-practice-phone' : 'standalone-practice-desktop';
  const page = await browser.newPage({viewport: mobile ? {width: 390, height: 844} : {width: 1280, height: 880},
    hasTouch: mobile, isMobile: mobile});
  try {
    evidence.phase = label;
    await begin(page, new URL('watch/practice.html', lessonURL), label);
    await page.getByText(strip(practice.question), {exact: true}).waitFor({state: 'visible'});
    const reportingEnabled = await page.evaluate(() => window.H5PIntegration.postUserStatistics);
    assert.equal(reportingEnabled, false, 'Standalone practice must not submit score data.');
    const incorrect = practice.answers.filter(({correct}) => !correct)[Number(mobile)];
    const correct = practice.answers.find(({correct}) => correct);
    await answer(page, strip(incorrect.text));
    await page.getByText(strip(incorrect.tipsAndFeedback.chosenFeedback), {exact: true}).waitFor({state: 'visible'});
    assert.equal(await page.evaluate(() => H5P.instances[0].getScore()), 0);
    await page.getByRole('button', {name: 'Clear your selection and try again.', exact: true}).click();
    await answer(page, strip(correct.text));
    await page.getByText(strip(correct.tipsAndFeedback.chosenFeedback), {exact: true}).waitFor({state: 'visible'});
    const score = await page.evaluate(() => H5P.instances[0].getScore());
    assert.equal(score, 1);
    const geometry = await page.evaluate(() => {
      const card = document.querySelector('.h5p-content');
      const interaction = card.querySelector('.h5p-question');
      const question = document.querySelector('.h5p-question-introduction');
      return {viewport: innerWidth, document: document.documentElement.scrollWidth, cardScroll: interaction.scrollTop,
        questionOffset: question.getBoundingClientRect().top - card.getBoundingClientRect().top};
    });
    assert(geometry.document <= geometry.viewport + 1 && geometry.cardScroll === 0 && geometry.questionOffset >= 0,
      JSON.stringify(geometry));
    await page.screenshot({path: join(evidencePath, label + '.png'), fullPage: true});
    return {label, wrongFeedback: strip(incorrect.tipsAndFeedback.chosenFeedback), retry: true, score,
      reportingEnabled, geometry};
  } finally {
    await page.close();
  }
}

async function main() {
  mkdirSync(evidencePath, {recursive: true});
  if (local) await new Promise((done) => server.listen(0, '127.0.0.1', done));
  let browser;
  try {
    const url = new URL(local ? 'http://127.0.0.1:' + server.address().port + lessonPrefix : target);
    evidence.url = url.href;
    evidence.activitySHA256 = provenance.activitySHA256;
    if (local) {
      evidence.mediaSHA256 = createHash('sha256').update(readFileSync(video)).digest('hex');
      assert.equal(evidence.mediaSHA256, config.video.sha256, 'Local MP4 differs from the verified lecture.');
    }
    browser = await chromium.launch({executablePath: chrome, headless: true});
    evidence.browser = browser.version();
    if (!local || localLesson) evidence.checks.push(await checkQueuedStart(browser, url));
    await checkFrame(browser, url, false);
    await checkFrame(browser, url, true);
    const standalone = await browser.newPage({viewport: {width: 1000, height: 670}});
    evidence.phase = 'standalone';
    await begin(standalone, new URL('watch/player.html', url), 'standalone');
    evidence.checks.push({label: 'standalone', source: await startPlayback(standalone.mainFrame(), url)});
    await standalone.screenshot({path: join(evidencePath, 'standalone.png')});
    await standalone.close();
    evidence.checks.push(await checkPractice(browser, url, false));
    evidence.checks.push(await checkPractice(browser, url, true));
    const unexpected = evidence.errors.filter((entry) => !(local && entry.type === 'AbortError' &&
      /-review$/.test(entry.phase) && /^The play\(\) request was interrupted by a call to pause\(\)/.test(entry.message)));
    assert.deepEqual(unexpected, []);
    assert(evidence.errors.length <= 6, 'More interruptions than the bounded native review transitions.');
    evidence.status = 'passed';
  } catch (error) {
    evidence.status = 'failed';
    evidence.problem = error.message;
    throw error;
  } finally {
    try {
      await browser?.close();
    } finally {
      if (server) server.close();
      writeFileSync(join(evidencePath, 'h5p-browser.json'), JSON.stringify(evidence, null, 2) + '\n');
    }
  }
}

main().catch((error) => { console.error(error); process.exitCode = 1; });
