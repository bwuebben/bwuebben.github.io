// Enlarge a plate in place. Without JavaScript, or with a modifier key held,
// each plate link opens its image file directly.
(() => {
  const viewer = document.querySelector('#viewer');
  if (!viewer || typeof viewer.showModal !== 'function') return;
  const image = viewer.querySelector('img');
  const caption = viewer.querySelector('p');

  document.querySelectorAll('.gallery-app a.plate').forEach(link => {
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      image.src = link.href;
      image.alt = link.querySelector('img').alt;
      caption.textContent = link.closest('figure').querySelector('.plate-title').textContent;
      viewer.showModal();
    });
  });

  viewer.querySelector('button').addEventListener('click', () => viewer.close());
  // A click on the backdrop lands on the dialog element itself.
  viewer.addEventListener('click', event => {
    if (event.target === viewer) viewer.close();
  });
})();

// Load the YouTube player only when asked. Without JavaScript, or with a
// modifier key held, every play link opens the film on YouTube instead.
(() => {
  const screen = document.querySelector('#screen');
  if (!screen) return;
  const id = screen.dataset.video;
  const host = 'https://www.youtube-nocookie.com';
  const chapters = [...document.querySelectorAll('.timeline li')];
  let frame = null;

  const send = (func, args = []) =>
    frame?.contentWindow?.postMessage(JSON.stringify({event: 'command', func, args}), host);

  function play(start) {
    if (!frame) {
      frame = document.createElement('iframe');
      frame.src = `${host}/embed/${id}?autoplay=1&rel=0&modestbranding=1&playsinline=1` +
        // loop=1 only takes effect when the video is also its own playlist.
        `&loop=1&playlist=${id}` +
        `&enablejsapi=1&origin=${encodeURIComponent(location.origin)}&start=${start}`;
      frame.title = 'What Does a Calabi–Yau Manifold Look Like? | Geometry Beyond Sight';
      frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      frame.allowFullscreen = true;
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      // Ask the player to report its time, which drives the chapter timeline.
      frame.addEventListener('load', () =>
        frame.contentWindow.postMessage(JSON.stringify({event: 'listening', id: 1, channel: 'widget'}), host));
      screen.replaceChildren(frame);
    } else {
      send('seekTo', [start, true]);
      send('playVideo');
    }
    const top = screen.getBoundingClientRect().top;
    if (top < 0 || top > innerHeight * 0.5) screen.scrollIntoView({behavior: 'smooth', block: 'center'});
  }

  document.querySelectorAll('.gallery-app [data-start]').forEach(link => {
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      play(Number(link.dataset.start));
    });
  });

  window.addEventListener('message', event => {
    if (event.origin !== host || !frame || event.source !== frame.contentWindow) return;
    let data;
    try { data = JSON.parse(event.data); } catch { return; }
    const time = data?.info?.currentTime;
    if (typeof time !== 'number') return;
    chapters.forEach(li => {
      const from = Number(li.style.getPropertyValue('--from'));
      const to = Number(li.style.getPropertyValue('--to'));
      const progress = Math.min(1, Math.max(0, (time - from) / (to - from)));
      li.querySelector('a').style.setProperty('--progress', progress);
      li.classList.toggle('is-playing', time >= from && time < to);
    });
  });
})();
