(() => {
  const stage = document.querySelector("#film .stage");
  const film = stage.querySelector("video");
  const button = stage.querySelector("button");
  const link = stage.querySelector("a");
  const small = matchMedia(stage.querySelector("source").media);
  const motion = matchMedia("(prefers-reduced-motion: reduce)");
  const network = navigator.connection;
  if (!film.canPlayType("video/mp4")) return;

  let visible = !("IntersectionObserver" in window);
  let intent;
  let position = 0;
  let failed = false;

  function showPlaying(playing) {
    button.dataset.playing = String(playing);
    button.setAttribute("aria-label", playing ? button.dataset.pause : button.dataset.play);
  }

  function sync() {
    if (failed) return;
    const enabled = intent ?? !(motion.matches || network?.saveData);
    if (!visible || document.hidden) {
      film.pause();
      return;
    }
    if (!enabled) {
      film.pause();
      // A static poster needs no media request. A paused film still needs a matching frame.
      if (!film.hasAttribute("src")) return;
    }
    const src = small.matches ? film.dataset.small : film.dataset.wide;
    if (film.getAttribute("src") !== src) {
      // Both edits have identical timing. Keep the last position through rapid rotations.
      if (film.readyState >= 2 && !film.seeking) position = film.currentTime;
      film.classList.remove("ready");
      film.preload = enabled ? "none" : "metadata";
      film.src = src;
    }
    if (!enabled) return;
    film.play().catch(error => {
      if (error.name !== "AbortError" && film.paused) showPlaying(false);
    });
  }

  function toggle() {
    intent = film.paused;
    sync();
  }

  showPlaying(false);
  film.muted = true;
  link.hidden = true;
  button.hidden = false;
  button.addEventListener("click", toggle);
  film.addEventListener("click", toggle);
  film.addEventListener("loadedmetadata", () => {
    if (position > 0) film.currentTime = position;
  });
  function revealFrame() {
    if (!film.seeking && film.readyState >= 2) film.classList.add("ready");
  }
  for (const event of ["loadeddata", "seeked", "playing"]) {
    film.addEventListener(event, revealFrame);
  }
  for (const event of ["play", "pause"]) {
    film.addEventListener(event, () => showPlaying(!film.paused));
  }
  let lastPlayed = 0;
  film.addEventListener("timeupdate", () => {
    if (!film.duration) return;
    const played = film.currentTime / film.duration;
    // Reset the ring immediately when the film loops.
    button.classList.toggle("advancing", played > lastPlayed);
    button.style.setProperty("--played", played);
    lastPlayed = played;
  });
  film.addEventListener("error", () => {
    failed = true;
    film.classList.remove("ready");
    button.hidden = true;
    link.hidden = false;
  });
  small.addEventListener("change", sync);
  network?.addEventListener("change", sync);
  motion.addEventListener("change", () => {
    if (intent !== false) intent = undefined;
    sync();
  });
  document.addEventListener("visibilitychange", sync);
  window.addEventListener("pageshow", sync);
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      sync();
    }).observe(stage);
  } else {
    sync();
  }
})();
