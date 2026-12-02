(function connectBandFoldingLecture() {
  const sameOrigin = window.location.origin;
  const holder = document.querySelector('.h5p-content');
  let pendingSeek;
  let player;
  let previousHeight;
  const send = (type, details = {}) => {
    if (window.parent !== window && sameOrigin !== 'null') {
      window.parent.postMessage({type: `sif3008-band-folding-h5p-${type}`, ...details}, sameOrigin);
    }
  };
  const updateHeight = () => {
    const height = Math.ceil(holder?.getBoundingClientRect().height ?? 0);
    if (height > 0 && height !== previousHeight) {
      previousHeight = height;
      send('size', {height});
    }
  };
  const seekWhenReady = () => {
    if (!pendingSeek || !player?.video || !(player.video.getDuration() > 0)) return;
    const {seconds, play} = pendingSeek;
    pendingSeek = undefined;
    player.seek(Math.min(seconds, player.video.getDuration()));
    if (play) player.play();
  };
  window.addEventListener('message', (event) => {
    const message = event.data;
    if (event.origin !== sameOrigin || event.source !== window.parent ||
        message?.type !== 'sif3008-band-folding-h5p-seek' || !Number.isFinite(message.seconds) || message.seconds < 0) return;
    pendingSeek = {seconds: message.seconds, play: message.play === true};
    seekWhenReady();
  });
  if (holder && 'ResizeObserver' in window) new ResizeObserver(updateHeight).observe(holder);
  document.addEventListener('fullscreenchange', updateHeight);
  const attemptStart = setInterval(() => {
    player = window.H5P?.instances?.find((instance) => typeof instance.seek === 'function' && instance.video);
    if (!player) return;
    clearInterval(attemptStart);
    send('ready');
    updateHeight();
    player.video.on('loaded', seekWhenReady);
    player.video.on('error', () => send('error', {message: 'The embedded lecture could not be played.'}));
    seekWhenReady();
  }, 120);
  setTimeout(() => {
    clearInterval(attemptStart);
    if (!player) send('error', {message: 'The interactive player could not be initialized.'});
  }, 15000);
})();
