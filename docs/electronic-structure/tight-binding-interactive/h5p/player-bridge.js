{
  const origin = window.location.origin;
  const holder = document.querySelector('.h5p-content');
  const prefix = 'sif3008-tight-binding-h5p-';
  let player;
  let pendingSeek;
  let previousHeight;

  function send(type, details = {}) {
    if (window.parent !== window && origin !== 'null') {
      window.parent.postMessage({type: prefix + type, ...details}, origin);
    }
  }

  function reportHeight() {
    const height = Math.ceil(holder.getBoundingClientRect().height);
    if (!document.fullscreenElement && height > 0 && height !== previousHeight) {
      previousHeight = height;
      send('size', {height});
    }
  }

  function seekWhenReady() {
    if (!pendingSeek || !player?.video || !(player.video.getDuration() > 0)) return;
    const {seconds, play} = pendingSeek;
    pendingSeek = undefined;
    player.seek(Math.min(seconds, player.video.getDuration()));
    if (play && player.currentState !== H5P.Video.PLAYING) player.play();
  }

  function setCaptionLanguages() {
    // H5P Video 1.6.81 assigns a camel-case property. HTML exposes the srclang attribute.
    for (const track of holder.querySelectorAll('video track')) {
      if (track.srcLang && !track.srclang) track.srclang = track.srcLang;
    }
  }

  window.addEventListener('message', (event) => {
    const message = event.data;
    if (event.origin !== origin || event.source !== window.parent ||
        message?.type !== prefix + 'seek' || !Number.isFinite(message.seconds) || message.seconds < 0) return;
    pendingSeek = {seconds: message.seconds, play: message.play === true};
    seekWhenReady();
  });

  new ResizeObserver(reportHeight).observe(holder);
  document.addEventListener('fullscreenchange', reportHeight);
  const discover = setInterval(() => {
    player = window.H5P?.instances?.find((instance) => instance.video && typeof instance.seek === 'function');
    if (!player) return;
    clearInterval(discover);
    if (holder.dataset.captionsStartOff === 'true') {
      // The adapter marks its first track default. Keep the on-screen captions visible by themselves.
      player.video.setCaptionsTrack(null);
      player.video.once('captions', () => player.video.setCaptionsTrack(null));
    }
    setCaptionLanguages();
    player.video.on('loaded', setCaptionLanguages);
    player.video.on('loaded', seekWhenReady);
    player.video.on('error', () => send('error', {message: 'The embedded lecture could not play.'}));
    send('ready');
    reportHeight();
    seekWhenReady();
  }, 100);

  setTimeout(() => {
    clearInterval(discover);
    if (!player) send('error', {message: 'The interactive player could not start.'});
  }, 15000);
}
