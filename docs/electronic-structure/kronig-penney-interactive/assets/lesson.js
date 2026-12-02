const player = document.querySelector('#lecture-player');
const status = document.querySelector('#player-status');
const chapters = document.querySelector('#lecture-chapters');
const directVideo = document.querySelector('#direct-video');
const channel = 'sif3008-kronig-penney-h5p';
let ready = false;
let pendingChapter = null;
let readyTimer;

function seek(chapter) {
  if (!ready) {
    pendingChapter = chapter;
    status.textContent = 'The player is loading. Your chapter selection is queued.';
    return;
  }
  player.contentWindow.postMessage({
    type: `${channel}-seek`, seconds: chapter.seconds, play: false,
  }, window.location.origin);
  status.textContent = `Selected chapter: ${chapter.title}.`;
}

window.addEventListener('message', (event) => {
  if (event.origin !== window.location.origin || event.source !== player.contentWindow) return;
  const message = event.data;
  if (!message || typeof message !== 'object') return;
  if (message.type === `${channel}-ready`) {
    ready = true;
    window.clearTimeout(readyTimer);
    status.textContent = '';
    if (pendingChapter) {
      seek(pendingChapter);
      pendingChapter = null;
    }
  } else if (message.type === `${channel}-size` && Number.isFinite(message.height)) {
    player.style.height = `${Math.max(150, Math.min(2200, Math.ceil(message.height)))}px`;
  } else if (message.type === `${channel}-error`) {
    ready = false;
    status.textContent = 'The interactive player reported a problem. Open the video file to watch.';
  }
});

async function loadLecture() {
  const response = await fetch(new URL('lecture.json', import.meta.url));
  if (!response.ok) throw new Error(`Lecture configuration returned ${response.status}`);
  const config = await response.json();
  const chapterButtons = config.chapters.map((chapter) => {
    const seconds = chapter.startFrame / config.video.fps;
    const rounded = Math.floor(seconds);
    const item = document.createElement('li');
    const button = document.createElement('button');
    button.type = 'button';
    const time = document.createElement('time');
    time.dateTime = `PT${seconds.toFixed(3)}S`;
    time.textContent = `${Math.floor(rounded / 60)}:${String(rounded % 60).padStart(2, '0')}`;
    const title = document.createElement('span');
    title.textContent = chapter.title;
    button.append(time, title);
    button.addEventListener('click', () => seek({ title: chapter.title, seconds }));
    item.append(button);
    return item;
  });
  chapters.replaceChildren(...chapterButtons);
  directVideo.href = config.video.path;
  readyTimer = window.setTimeout(() => {
    if (!ready) status.textContent = 'The player is taking longer to load. The video file is available below.';
  }, 12_000);
  player.src = config.h5p.player;
}

loadLecture().catch(() => {
  status.textContent = 'The lecture configuration could not load. Open the video file to watch.';
});
