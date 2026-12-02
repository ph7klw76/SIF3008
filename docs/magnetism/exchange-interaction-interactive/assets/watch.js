// Parent controls use the same-origin Watch & Question player for every seek.
(async function initWatch() {
  if (window.location.protocol === 'file:') return;
  const section = document.getElementById('watch');
  const iframe = document.getElementById('watch-player');
  const list = document.getElementById('watch-chapters');
  const status = document.getElementById('watch-status');
  const prefix = 'sif3008-exchange-h5p-';
  let ready = false;
  let queuedSeek = null;

  function sendSeek(seek) {
    iframe.contentWindow.postMessage({ type: prefix + 'seek', ...seek }, window.location.origin);
  }

  window.addEventListener('message', (event) => {
    if (event.origin !== window.location.origin || event.source !== iframe.contentWindow) return;
    const message = event.data;
    if (!message || typeof message !== 'object') return;
    if (message.type === prefix + 'ready') {
      ready = true;
      status.hidden = true;
      if (queuedSeek) {
        sendSeek(queuedSeek);
        queuedSeek = null;
      }
    }
    if (message.type === prefix + 'size' && Number.isFinite(message.height)) {
      iframe.style.height = Math.ceil(Math.max(180, Math.min(1800, message.height))) + 'px';
      iframe.classList.add('has-size');
    }
    if (message.type === prefix + 'error') {
      status.textContent = 'The interactive player reported an error. You can open the video from the chapter panel.';
      status.hidden = false;
    }
  });

  try {
    const response = await fetch('watch/timeline-derived.json');
    if (!response.ok) throw new Error('The video chapter data is unavailable.');
    const config = await response.json();
    for (const chapter of config.chapters) {
      const button = document.createElement('button');
      const time = document.createElement('span');
      const title = document.createElement('span');
      button.type = 'button';
      button.dataset.watchChapter = chapter.id;
      button.dataset.watchSeek = chapter.seconds;
      const seconds = Math.floor(chapter.seconds);
      time.textContent = Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0');
      title.textContent = chapter.title;
      button.append(time, title);
      button.addEventListener('click', () => {
        const seek = { seconds: chapter.seconds, play: true };
        if (ready) {
          sendSeek(seek);
        } else {
          queuedSeek = seek;
          status.hidden = false;
          status.textContent = 'Loading the player and opening ' + chapter.title + '.';
        }
      });
      list.append(button);
    }
    document.getElementById('watch-direct').href = config.video.path;
    iframe.src = 'watch/player.html';
  } catch (error) {
    status.textContent = error.message;
    status.hidden = false;
    return;
  }
  section.hidden = false;
  document.getElementById('watch-nav').hidden = false;
  document.getElementById('watch-hero').hidden = false;
  document.getElementById('explore-hero').hidden = true;
})();
