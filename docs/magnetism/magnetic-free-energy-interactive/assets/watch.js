// Chapter controls seek the same H5P player that displays the timed questions.
(async function setupWatch() {
  const frame = document.getElementById('watch-player');
  const status = document.getElementById('watch-status');
  const chapters = document.getElementById('watch-chapters');
  const prefix = 'sif3008-magnetic-h5p-';
  let queued;
  let ready = false;

  function seek(chapter) {
    frame.contentWindow.postMessage({type: prefix + 'seek', seconds: chapter.seconds, play: true}, location.origin);
  }

  window.addEventListener('message', (event) => {
    if (event.origin !== location.origin || event.source !== frame.contentWindow) return;
    const message = event.data;
    if (message?.type === prefix + 'ready') {
      ready = true;
      status.hidden = true;
      if (queued) { seek(queued); queued = undefined; }
    }
    if (message?.type === prefix + 'size' && Number.isFinite(message.height)) {
      frame.style.height = `${Math.ceil(Math.max(175, Math.min(2200, message.height)))}px`;
      frame.classList.add('has-size');
    }
    if (message?.type === prefix + 'error') {
      ready = false;
      status.textContent = 'The interactive player reported an error. The video and caption downloads are available below.';
      status.hidden = false;
    }
  });

  if (location.protocol === 'file:') {
    status.textContent = 'Open this lesson in a served course preview to use the timed questions.';
    return;
  }

  try {
    const response = await fetch('watch/timeline-derived.json');
    if (!response.ok) throw new Error('The lecture chapter data is unavailable.');
    const configuration = await response.json();
    for (const chapter of configuration.chapters) {
      const button = document.createElement('button');
      const time = document.createElement('span');
      const title = document.createElement('span');
      const seconds = Math.floor(chapter.seconds);
      button.type = 'button';
      button.dataset.watchChapter = chapter.id;
      button.dataset.watchSeek = chapter.seconds;
      time.textContent = `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;
      title.textContent = chapter.title;
      button.append(time, title);
      button.addEventListener('click', () => {
        if (ready) { seek(chapter); return; }
        queued = chapter;
        frame.loading = 'eager';
        status.textContent = `Loading the player and opening ${chapter.title}.`;
        status.hidden = false;
      });
      chapters.append(button);
    }
    const media = new URL(configuration.video.browserPath, new URL('watch/', location.href));
    if (media.origin !== location.origin) throw new Error('The configured media is outside this course site.');
    document.getElementById('watch-direct').href = media.href;
    frame.src = 'watch/player.html';
  } catch (error) {
    status.textContent = error.message;
    status.hidden = false;
  }
})();
