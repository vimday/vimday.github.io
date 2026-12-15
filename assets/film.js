(() => {
  const scene = document.querySelector(".harbour");
  const loop = scene.querySelector("video");
  const toggle = scene.querySelector(".loop-toggle");
  const watch = scene.querySelector(".watch-film");
  const cinema = document.querySelector(".cinema");
  const film = cinema.querySelector("video");
  const small = matchMedia(scene.querySelector("source").media);
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const network = navigator.connection;
  let visible = false;
  let requested;

  // Keep the responsive still visible until the decoder has produced a frame.
  function controls(playing) {
    toggle.dataset.playing = String(playing);
    toggle.setAttribute("aria-label", playing ? toggle.dataset.pause : toggle.dataset.play);
  }

  function update() {
    const enabled = requested ?? (!motion.matches && !network?.saveData);
    if (!enabled || !visible || document.hidden || cinema.open) {
      loop.pause();
      return;
    }
    const src = small.matches ? loop.dataset.small : loop.dataset.wide;
    if (loop.getAttribute("src") !== src) {
      loop.hidden = true;
      loop.src = src;
    }
    loop.play().catch(error => {
      if (error.name !== "AbortError") controls(false);
    });
  }

  if (!loop.canPlayType('video/mp4; codecs="avc1.640020"')) return;
  controls(false);
  toggle.hidden = false;
  toggle.addEventListener("click", () => {
    requested = loop.paused;
    update();
  });
  loop.addEventListener("playing", () => {
    loop.hidden = false;
    controls(true);
  });
  loop.addEventListener("pause", () => controls(false));
  loop.addEventListener("error", () => {
    loop.hidden = toggle.hidden = true;
  });
  small.addEventListener("change", update);
  motion.addEventListener("change", () => {
    requested = undefined;
    update();
  });
  network?.addEventListener("change", update);
  document.addEventListener("visibilitychange", update);
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      update();
    }).observe(scene);
  } else {
    visible = true;
    update();
  }

  // The ordinary link remains usable without script, with modifier keys or in older browsers.
  if (!cinema.showModal) return;
  watch.setAttribute("aria-haspopup", "dialog");
  watch.addEventListener("click", event => {
    if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    // Keep the chosen cut through rotation so the sound and playhead never jump.
    const portrait = matchMedia("(max-width: 50rem) and (orientation: portrait)").matches;
    cinema.classList.toggle("portrait", portrait);
    cinema.showModal();
    update();
    film.src = portrait ? watch.dataset.portrait : watch.href;
    film.play().catch(() => {
      // Native controls remain available when automatic playback is restricted.
    });
  });
  cinema.querySelector("button").addEventListener("click", () => cinema.close());
  cinema.addEventListener("click", event => {
    if (event.target === cinema) cinema.close();
  });
  cinema.addEventListener("close", () => {
    film.pause();
    film.removeAttribute("src");
    film.load();
    update();
  });
})();
