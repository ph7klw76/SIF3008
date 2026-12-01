const byId = (id) => document.getElementById(id);
const make = (tag, text, className) => {
  const element = document.createElement(tag);
  if (text) element.textContent = text;
  if (className) element.className = className;
  return element;
};

const frame = byId('lecture-video');
const playerStatus = byId('player-status');
const loadButton = byId('load-video');
let lecture;
let mounted = false;
let ready = false;
let pendingSeek = null;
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
  return `https://youtu.be/${lecture.video.id}${seconds > 0 ? `?t=${Math.floor(seconds)}` : ''}`;
}

function mountVideo() {
  if (mounted) return;
  mounted = true;
  byId('player-poster').hidden = true;
  frame.hidden = false;
  showStatus('Loading interactive video…');
  frame.src = lecture.h5p.player;
  loadTimeout = setTimeout(() => {
    if (!ready) showStatus('The player is taking longer than usual. You can open the lecture on YouTube or use the transcript.');
  }, 18000);
}

function sendSeek() {
  if (!ready || !pendingSeek) return;
  frame.contentWindow.postMessage({type: 'sif3008-drude-h5p-seek', ...pendingSeek}, location.origin);
  pendingSeek = null;
}

function jumpLink(anchor, seconds, {scroll = false, play = true} = {}) {
  anchor.href = watchUrl(seconds);
  anchor.addEventListener('click', (event) => {
    if (event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    pendingSeek = {seconds, play};
    mountVideo();
    sendSeek();
    if (scroll) byId('watch').scrollIntoView();
  });
}

window.addEventListener('message', (event) => {
  if (event.origin !== location.origin || event.source !== frame.contentWindow) return;
  const data = event.data;
  if (!data || typeof data !== 'object') return;
  if (data.type === 'sif3008-drude-h5p-ready') {
    ready = true;
    clearTimeout(loadTimeout);
    showStatus('');
    sendSeek();
  } else if (data.type === 'sif3008-drude-h5p-size' && Number.isFinite(data.height)) {
    frame.style.height = `${Math.min(1600, Math.max(230, Math.ceil(data.height)))}px`;
  } else if (data.type === 'sif3008-drude-h5p-error') {
    ready = false;
    clearTimeout(loadTimeout);
    showStatus('The interactive video could not load. Open the lecture on YouTube, read the transcript, or continue with the checks below.');
  }
});

function addChapters(chapters) {
  const list = byId('chapters');
  for (const item of chapters) {
    const chapter = make('li');
    const link = make('a');
    link.append(make('span', timeLabel(item.seconds), 'time'), make('span', item.title));
    jumpLink(link, item.seconds);
    chapter.append(link);
    list.append(chapter);
  }
  for (const link of document.querySelectorAll('[data-chapter]')) {
    const chapter = chapters.find(({id}) => id === link.dataset.chapter);
    if (chapter) {
      link.setAttribute('aria-label', `Watch ${chapter.title}`);
      jumpLink(link, chapter.seconds, {scroll: true});
    }
  }
}

function addTranscript(cues) {
  const details = document.querySelector('.transcript');
  const populate = () => {
    if (!details.open) return;
    details.removeEventListener('toggle', populate);
    const list = make('ul');
    list.setAttribute('aria-label', 'Timed transcript');
    for (const cue of cues) {
      const item = make('li');
      const link = make('a', timeLabel(cue.seconds), 'time');
      link.setAttribute('aria-label', `Play from ${timeLabel(cue.seconds)}`);
      jumpLink(link, cue.seconds, {scroll: true});
      item.append(link, make('span', cue.text));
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
    question.choices.forEach((choice, index) => {
      const label = make('label');
      const input = make('input');
      input.type = 'radio';
      input.name = 'answer';
      input.value = String(index);
      input.required = true;
      label.append(input, make('span', choice.text));
      group.append(label);
    });
    const buttons = make('div', '', 'practice-actions');
    const submit = make('button', 'Check answer', 'button button-primary');
    submit.type = 'submit';
    const reset = make('button', 'Reset', 'button');
    reset.type = 'reset';
    buttons.append(submit, reset);
    const feedback = make('p', '', 'feedback');
    feedback.setAttribute('role', 'status');
    const review = make('a', 'Review this idea in the video', 'review-link');
    review.hidden = true;
    const chapter = chapters.find(({id}) => id === question.reviewChapter);
    if (chapter) jumpLink(review, chapter.seconds, {scroll: true});
    form.append(group, buttons, feedback, review);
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
  if (!/^[A-Za-z0-9_-]{11}$/.test(lecture.video.id) || !lecture.h5p.player.startsWith('h5p/')) {
    throw new Error('Invalid lecture configuration');
  }
  byId('youtube-link').href = watchUrl();
  const h5pDownload = byId('h5p-download');
  h5pDownload.href = lecture.h5p.download;
  h5pDownload.download = '';
  h5pDownload.hidden = false;
  addChapters(lecture.chapters);
  addTranscript(lecture.captions);
  addPractice(lecture.practice, lecture.chapters);
  loadButton.disabled = false;
  loadButton.addEventListener('click', () => {
    mountVideo();
    frame.focus();
  });
}

configureLecture().catch(() => showStatus('The interactive materials could not load. The lecture notes and caption download are available.'));
import('../lab/drude-explorer.js').then(({mountDrudeExplorer}) => {
  mountDrudeExplorer(byId('drude-explorer'));
}).catch(() => {
  byId('drude-explorer').textContent = 'The explorer could not load. Download the Python notebook to run the same model.';
});
