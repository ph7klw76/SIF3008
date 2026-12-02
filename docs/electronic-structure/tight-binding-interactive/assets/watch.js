const host = document.querySelector('[data-watch-player]');
const prefix = 'sif3008-tight-binding-h5p-';

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function clock(seconds) {
  const total = Math.floor(seconds);
  return Math.floor(total / 60) + ':' + String(total % 60).padStart(2, '0');
}

function renderWatch({video, captionPath, h5p, chapters, captions}) {
  const media = new URL(video.path, document.baseURI);
  const frame = element('iframe', '', 'watch__frame');
  frame.title = 'Watch & Question interactive lecture';
  frame.allow = 'autoplay; fullscreen';
  frame.allowFullscreen = true;
  const player = element('div', '', 'watch__player');
  const status = element('p', '', 'watch__status');
  status.setAttribute('role', 'status');
  status.hidden = true;
  player.append(frame, status);
  const chapterBox = element('nav', '', 'watch__chapters');
  const chapterTitle = element('h3', 'Chapters');
  chapterTitle.id = 'watch-chapters';
  chapterBox.setAttribute('aria-labelledby', chapterTitle.id);
  const format = video.timingMode === 'captioned-visual-reading-intervals'
    ? 'Captioned video without audio'
    : 'English narration and captions';
  const duration = element('p', clock(Math.round(video.totalFrames / video.fps)) + ' · ' + format, 'watch__duration');
  const chapterList = element('ol', '', 'watch__chapter-list');
  chapterBox.append(chapterTitle, duration, chapterList);
  const layout = element('div', '', 'watch__layout');
  layout.append(player, chapterBox);
  let ready = false;
  let playbackFailed = false;
  let pendingSeek;

  function showStatus(message) {
    status.textContent = message;
    status.hidden = !message;
  }

  function sendSeek() {
    if (!ready || !pendingSeek) return;
    frame.contentWindow.postMessage({type: prefix + 'seek', ...pendingSeek}, location.origin);
    pendingSeek = undefined;
  }

  function linkToTime(label, startFrame) {
    const seconds = startFrame / video.fps;
    const link = element('a', label);
    link.href = new URL('#t=' + seconds, media);
    link.addEventListener('click', (event) => {
      if (playbackFailed || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      frame.scrollIntoView({block: 'nearest'});
      pendingSeek = {seconds, play: true};
      sendSeek();
    });
    return link;
  }

  for (const {title, startFrame} of chapters) {
    const item = element('li');
    const link = linkToTime('', startFrame);
    link.append(element('span', clock(startFrame / video.fps), 'watch__time'), element('span', title));
    item.append(link);
    chapterList.append(item);
  }
  const actions = element('ul', '', 'watch__actions');
  for (const [label, href, download] of [
    ['Open video', video.path, false],
    ['Download captions', captionPath, true],
    ['Download H5P activity', h5p.download, true],
  ]) {
    const item = element('li');
    const link = element('a', label);
    link.href = href;
    if (download) link.download = '';
    item.append(link);
    actions.append(item);
  }
  const transcript = element('details', '', 'watch__transcript');
  transcript.append(element('summary', 'Read the transcript'));
  transcript.addEventListener('toggle', function expandTranscript() {
    if (!transcript.open) return;
    transcript.removeEventListener('toggle', expandTranscript);
    const list = element('ol', '', 'watch__transcript-list');
    for (const {text, startFrame} of captions) {
      const item = element('li');
      const stamp = clock(startFrame / video.fps);
      const link = linkToTime(stamp, startFrame);
      link.setAttribute('aria-label', 'Play from ' + stamp);
      link.className = 'watch__time';
      item.append(link, element('span', text.replaceAll('\n', ' ')));
      list.append(item);
    }
    transcript.append(list);
  });
  host.replaceChildren(layout, actions, transcript);

  const timeout = setTimeout(() => {
    if (!ready) showStatus('The player is taking longer than usual. You can open the video or read the transcript below.');
  }, 15000);
  window.addEventListener('message', (event) => {
    const message = event.data;
    if (event.origin !== location.origin || event.source !== frame.contentWindow || !message) return;
    if (message.type === prefix + 'ready') {
      ready = true;
      clearTimeout(timeout);
      showStatus('');
      sendSeek();
    } else if (message.type === prefix + 'size' && Number.isFinite(message.height) && message.height > 0) {
      frame.style.height = Math.min(2000, Math.ceil(message.height)) + 'px';
    } else if (message.type === prefix + 'error') {
      playbackFailed = true;
      clearTimeout(timeout);
      showStatus('The interactive player stopped. You can open the video or read the transcript below.');
    }
  });
  frame.src = h5p.player;
}

if (host) {
  fetch(new URL('./lecture.json', import.meta.url), { cache: 'no-cache' })
    .then((response) => {
      if (!response.ok) throw new Error('Lecture configuration unavailable');
      return response.json();
    })
    .then(renderWatch)
    .catch(() => {
      host.replaceChildren(element('p', 'The interactive video could not start.'));
      const direct = element('a', 'Open the lecture video');
      direct.href = 'media/tight-binding-jett.mp4';
      host.append(direct);
    });
}
