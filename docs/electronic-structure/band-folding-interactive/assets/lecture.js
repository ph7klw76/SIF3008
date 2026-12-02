const byId = (id) => document.getElementById(id);
const make = (tag, text, className) => {
  const element = document.createElement(tag);
  if (text) element.textContent = text;
  if (className) element.className = className;
  return element;
};

const bridge = 'sif3008-band-folding-h5p-';
const videoFrame = byId('lecture-video');
const playerStatus = byId('player-status');
const loadButton = byId('load-video');
let lecture;
let mounted = false;
let ready = false;
let failed = false;
let pendingSeek;
let loadTimeout;

function showStatus(message) {
  playerStatus.textContent = message;
  playerStatus.hidden = !message;
}

function timeLabel(seconds) {
  const total = Math.floor(seconds);
  return `${Math.floor(total / 60)}:${String(total % 60).padStart(2, '0')}`;
}

function watchUrl(seconds = 0) {
  const url = new URL(lecture.video.url);
  if (seconds > 0) url.searchParams.set('t', String(Math.floor(seconds)));
  return url.href;
}

function mountVideo() {
  if (mounted) return;
  mounted = true;
  byId('player-poster').hidden = true;
  videoFrame.hidden = false;
  showStatus('Loading interactive video…');
  videoFrame.src = lecture.h5p.player;
  loadTimeout = setTimeout(() => {
    if (!ready) showStatus('The player is taking longer than usual. You can open the lecture on YouTube or read the transcript.');
  }, 18000);
}

function sendSeek() {
  if (!ready || !pendingSeek) return;
  videoFrame.contentWindow.postMessage({type: bridge + 'seek', ...pendingSeek}, location.origin);
  pendingSeek = undefined;
}

function jumpLink(anchor, startFrame, scroll = false) {
  const seconds = startFrame / lecture.video.fps;
  anchor.href = watchUrl(seconds);
  anchor.addEventListener('click', (event) => {
    if (failed || event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    pendingSeek = {seconds, play: true};
    mountVideo();
    sendSeek();
    if (scroll) byId('watch').scrollIntoView();
  });
}

window.addEventListener('message', (event) => {
  if (event.origin !== location.origin || event.source !== videoFrame.contentWindow) return;
  const message = event.data;
  if (!message || typeof message !== 'object') return;
  if (message.type === bridge + 'ready') {
    ready = true;
    failed = false;
    clearTimeout(loadTimeout);
    showStatus('');
    sendSeek();
  } else if (message.type === bridge + 'size' && Number.isFinite(message.height) && message.height > 0) {
    videoFrame.style.height = `${Math.min(2000, Math.ceil(message.height))}px`;
  } else if (message.type === bridge + 'error') {
    ready = false;
    failed = true;
    clearTimeout(loadTimeout);
    showStatus('The interactive video could not load. Open the lecture on YouTube, read the transcript, or try the practice below.');
  }
});

function addChapters(chapters) {
  const list = byId('chapters');
  for (const {title, startFrame} of chapters) {
    const chapter = make('li');
    const link = make('a');
    link.append(make('span', timeLabel(startFrame / lecture.video.fps), 'time'), make('span', title));
    jumpLink(link, startFrame);
    chapter.append(link);
    list.append(chapter);
  }
  for (const link of document.querySelectorAll('[data-chapter]')) {
    const chapter = chapters.find(({id}) => id === link.dataset.chapter);
    if (!chapter) continue;
    link.setAttribute('aria-label', `Watch ${chapter.title}`);
    jumpLink(link, chapter.startFrame, true);
  }
}

function addTranscript(captions) {
  const details = document.querySelector('.transcript');
  const populate = () => {
    if (!details.open) return;
    details.removeEventListener('toggle', populate);
    const list = make('ul');
    list.setAttribute('aria-label', 'Timed transcript');
    for (const {text, startFrame} of captions) {
      const item = make('li');
      const stamp = timeLabel(startFrame / lecture.video.fps);
      const link = make('a', stamp, 'time');
      link.setAttribute('aria-label', `Play from ${stamp}`);
      jumpLink(link, startFrame, true);
      item.append(link, make('span', text.replaceAll('\n', ' ')));
      list.append(item);
    }
    byId('transcript-content').replaceChildren(list);
  };
  details.addEventListener('toggle', populate);
  populate();
}

function addPractice(questions, chapters) {
  const target = byId('practice-questions');
  for (const question of questions) {
    const form = make('form', '', 'practice-card');
    const group = make('fieldset');
    group.append(make('legend', question.prompt));
    question.choices.forEach(({text}, index) => {
      const label = make('label');
      const input = make('input');
      input.type = 'radio';
      input.name = 'answer';
      input.value = String(index);
      input.required = true;
      label.append(input, make('span', text));
      group.append(label);
    });
    const actions = make('div', '', 'practice-actions');
    const submit = make('button', 'Check answer', 'button button-primary');
    submit.type = 'submit';
    const reset = make('button', 'Reset', 'button');
    reset.type = 'reset';
    actions.append(submit, reset);
    const feedback = make('p', '', 'feedback');
    feedback.setAttribute('role', 'status');
    const review = make('a', 'Review this idea in the video', 'review-link');
    review.hidden = true;
    const chapter = chapters.find(({id}) => id === question.reviewChapter);
    if (chapter) jumpLink(review, chapter.startFrame, true);
    form.append(group, actions, feedback, review);
    form.addEventListener('submit', (event) => {
      event.preventDefault();
      const selection = Number(new FormData(form).get('answer'));
      const correct = selection === question.answerIndex;
      feedback.dataset.correct = String(correct);
      feedback.textContent = question.choices[selection].feedback;
      review.hidden = correct || !chapter;
    });
    form.addEventListener('reset', () => {
      feedback.textContent = '';
      delete feedback.dataset.correct;
      review.hidden = true;
    });
    target.append(form);
  }
}

async function configureLecture() {
  const response = await fetch(new URL('./lecture.json', import.meta.url));
  if (!response.ok) throw new Error(`Lecture configuration returned ${response.status}`);
  lecture = await response.json();
  const {video, h5p, chapters, captions, practice} = lecture;
  if (!/^[A-Za-z0-9_-]{11}$/.test(video.id) || video.url !== `https://youtu.be/${video.id}` ||
      !Number.isInteger(video.fps) || video.fps < 1 || !Number.isFinite(video.renderedSeconds) ||
      !/^h5p\/[\w.-]+\.html$/.test(h5p.player) || !/^h5p\/[\w.-]+\.h5p$/.test(h5p.download)) {
    throw new Error('Invalid lecture configuration');
  }
  byId('youtube-link').href = watchUrl();
  byId('h5p-download').href = h5p.download;
  const duration = byId('duration');
  duration.textContent = timeLabel(Math.round(video.renderedSeconds));
  duration.hidden = false;
  addChapters(chapters);
  addTranscript(captions);
  addPractice(practice, chapters);
  loadButton.disabled = false;
  loadButton.addEventListener('click', () => {
    mountVideo();
    videoFrame.focus();
  });
}

configureLecture().catch(() => showStatus('The interactive materials could not load. The lecture notes and caption download are available.'));

const explorer = byId('band-folding-explorer');
import('../lab/band-folding-explorer.js').then(({mountBandFoldingExplorer}) => {
  mountBandFoldingExplorer(explorer);
}).catch(() => {
  explorer.textContent = 'The explorer could not load. Download the Python notebook below to run the model.';
});
