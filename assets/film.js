(() => {
  const scene = document.querySelector(".stage");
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
      loop.classList.remove("ready");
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
    loop.classList.add("ready");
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

  // The link works on its own and remains available to modified clicks.
  if (!cinema.showModal) return;
  const player = cinema.querySelector(".player");
  const find = selector => player.querySelector(selector);
  const play = find(".playback");
  const volume = find(".volume");
  const full = find(".fullscreen");
  const seek = find("input");
  const preview = find(".scrub-preview");
  const clock = find("time");
  const chapters = [...player.querySelectorAll("[data-time]")];
  const errorLink = find(".film-error");
  const products = find(".next-products");
  let closing = false;
  let idle;
  let animation;
  let scrubbing = false;
  let resumeAfterScrub = false;
  const stamp = t => Math.floor(t / 60) + ":" + String(Math.floor(t % 60)).padStart(2, "0");

  function state(button, on) {
    if (button.hasAttribute("data-on") === on) return;
    const next = button.dataset.alt;
    button.dataset.alt = button.getAttribute("aria-label");
    button.setAttribute("aria-label", next);
    button.toggleAttribute("data-on", on);
  }

  function reveal() {
    clearTimeout(idle);
    player.classList.remove("quiet");
    if (!film.paused && !scrubbing && !player.classList.contains("failed")) {
      idle = setTimeout(() => {
        if (!film.paused && !scrubbing && !player.querySelector(".transport :focus-visible, .transport:hover")) {
          player.classList.add("quiet");
        }
      }, 2300);
    }
  }

  function sync() {
    const t = film.currentTime;
    products.hidden = !film.ended;
    clock.textContent = stamp(t);
    if (!scrubbing) seek.value = t;
    seek.setAttribute("aria-valuetext", stamp(Number(seek.value)));
    seek.style.setProperty("--played", 100 * seek.value / seek.max + "%");
    chapters.forEach((button, i) => {
      const current = t >= Number(button.dataset.time) && t < Number(chapters[i + 1]?.dataset.time ?? 26.5);
      if (current) button.setAttribute("aria-current", "true");
      else button.removeAttribute("aria-current");
    });
  }

  function playback() {
    state(play, !film.paused);
    player.classList.toggle("playing", !film.paused);
    reveal();
  }

  function start() {
    film.play().catch(playback);
  }

  function toggleFilm() {
    if (film.paused) start();
    else film.pause();
  }

  // Keep the same cut while the device rotates. Only geometry changes.
  function transition(out) {
    animation?.cancel();
    if (motion.matches || !player.animate) return;
    const from = scene.getBoundingClientRect();
    const to = player.getBoundingClientRect();
    const dx = from.x + from.width / 2 - to.x - to.width / 2;
    const dy = from.y + from.height / 2 - to.y - to.height / 2;
    const scale = Math.min(from.width / to.width, from.height / to.height);
    const origin = { transform: "translate(" + dx + "px, " + dy + "px) scale(" + scale + ")", opacity: .35 };
    const center = { transform: "none", opacity: 1 };
    animation = player.animate(out ? [center, origin] : [origin, center], {
      duration: out ? 210 : 390, easing: "cubic-bezier(.22, 1, .36, 1)"
    });
    return animation.finished.catch(() => {});
  }

  watch.setAttribute("aria-haspopup", "dialog");
  watch.addEventListener("click", event => {
    if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const portrait = matchMedia("(max-width: 50rem) and (orientation: portrait)").matches;
    cinema.classList.toggle("portrait", portrait);
    player.classList.remove("failed", "started");
    products.hidden = true;
    errorLink.hidden = true;
    film.controls = false;
    film.src = errorLink.href = portrait ? watch.dataset.portrait : watch.href;
    cinema.showModal();
    update();
    sync();
    start();
    transition(false);
  });

  async function dismiss() {
    if (closing) return;
    closing = true;
    film.pause();
    if (document.fullscreenElement === player) await document.exitFullscreen().catch(() => {});
    await transition(true);
    cinema.close();
  }
  cinema.addEventListener("close", () => {
    closing = scrubbing = false;
    clearTimeout(idle);
    preview.hidden = true;
    film.pause();
    film.removeAttribute("src");
    film.load();
    watch.focus({ preventScroll: true });
    update();
  });
  cinema.addEventListener("cancel", event => { event.preventDefault(); dismiss(); });
  cinema.addEventListener("click", event => { if (event.target === cinema) dismiss(); });
  find(".dismiss").addEventListener("click", dismiss);
  film.addEventListener("error", () => {
    if (!cinema.open || !film.hasAttribute("src")) return;
    player.classList.add("failed");
    errorLink.hidden = false;
    reveal();
  });

  cinema.addEventListener("pointermove", reveal);
  player.addEventListener("focusin", reveal);
  player.addEventListener("pointerleave", reveal);
  find(".transport").addEventListener("pointerleave", reveal);
  film.addEventListener("click", event => {
    if (player.classList.contains("quiet") && (event.pointerType === "touch" || matchMedia("(pointer: coarse)").matches)) reveal();
    else toggleFilm();
  });
  film.addEventListener("playing", () => player.classList.add("started"));
  film.addEventListener("ended", () => {
    sync();
    playback();
  });
  film.addEventListener("play", playback);
  film.addEventListener("pause", playback);
  film.addEventListener("timeupdate", sync);
  film.addEventListener("loadedmetadata", sync);
  play.addEventListener("click", toggleFilm);
  find(".resume").addEventListener("click", start);
  volume.addEventListener("click", () => { film.muted = !film.muted; });
  film.addEventListener("volumechange", () => state(volume, film.muted));
  chapters.forEach(button => {
    const at = Number(button.dataset.time);
    const cut = document.createElement("span");
    cut.className = "cut";
    cut.style.left = (100 * at / seek.max) + "%";
    seek.after(cut);
    button.addEventListener("click", () => {
      film.currentTime = at;
      start();
      sync();
    });
  });

  function hint(event) {
    const box = seek.getBoundingClientRect();
    const x = Math.max(0, Math.min(event.clientX - box.x, box.width));
    const at = Math.min(29, Math.floor(x / box.width * 30));
    preview.hidden = false;
    preview.style.left = "clamp(5rem, " + x + "px, 100% - 5rem)";
    preview.style.backgroundPositionY = (100 * at / 29) + "%";
    preview.querySelector("span").textContent = stamp(at);
  }
  seek.addEventListener("pointermove", hint);
  seek.addEventListener("pointerleave", () => { preview.hidden = true; });
  seek.addEventListener("pointerdown", event => {
    hint(event);
    scrubbing = true;
    resumeAfterScrub = !film.paused;
    film.pause();
    seek.setPointerCapture(event.pointerId);
  });
  seek.addEventListener("input", () => { film.currentTime = Number(seek.value); sync(); });
  seek.addEventListener("lostpointercapture", () => {
    scrubbing = false;
    preview.hidden = true;
    if (resumeAfterScrub && cinema.open && !closing) start();
    sync();
  });
  full.hidden = !document.fullscreenEnabled && !film.webkitEnterFullscreen;
  full.addEventListener("click", async () => {
    if (document.fullscreenElement === player) await document.exitFullscreen();
    else if (document.fullscreenEnabled) await player.requestFullscreen().catch(() => film.webkitEnterFullscreen?.());
    else film.webkitEnterFullscreen?.();
  });
  document.addEventListener("fullscreenchange", () => state(full, document.fullscreenElement === player));
  cinema.addEventListener("keydown", event => {
    reveal();
    if (event.target === seek || event.metaKey || event.ctrlKey || event.altKey) return;
    if (event.key === " " && !event.target.matches("button:not(.dismiss)")) {
      event.preventDefault();
      toggleFilm();
    } else if (["ArrowRight", "ArrowLeft"].includes(event.key)) {
      event.preventDefault();
      film.currentTime = Math.max(0, film.currentTime + (event.key === "ArrowRight" ? 5 : -5));
    }
  });
})();
