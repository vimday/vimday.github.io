const brand = document.querySelector(".site-header .brand");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const stage = document.querySelector(".stage");
let frame;
const header = document.querySelector(".site-header");
let lastProgress;
let lastSpread;
let lastInset;

function renderBrand() {
  frame = undefined;
  const y = window.scrollY;
  header.classList.toggle("scrolled", y > 1);
  if (stage) {
    const bounds = stage.getBoundingClientRect();
    // Keep the sole control within reach when the frame extends below the fold.
    const inset = Math.max(0, Math.round(bounds.bottom - window.innerHeight));
    if (inset !== lastInset) {
      stage.style.setProperty("--below-fold", inset + "px");
      lastInset = inset;
    }
    const distance = bounds.top + y - header.offsetHeight;
    const spread = reducedMotion.matches ? 0 : Math.min(1, Math.max(0, y / Math.max(1, distance)));
    if (lastSpread !== spread) {
      stage.style.setProperty("--spread", spread * spread * (3 - 2 * spread));
      lastSpread = spread;
    }
  }
  const progress = reducedMotion.matches ? 0 : Math.min(1, Math.max(0, (y - 8) / 72));
  if (progress === lastProgress) return;
  lastProgress = progress;
  brand.style.setProperty("--brand-progress", progress);
  brand.toggleAttribute("data-compact", progress >= 0.5);
}

function scheduleBrand() {
  frame ??= window.requestAnimationFrame(renderBrand);
}

renderBrand();
window.addEventListener("scroll", scheduleBrand, { passive: true });
window.addEventListener("pageshow", scheduleBrand);
window.addEventListener("resize", scheduleBrand);
reducedMotion.addEventListener("change", scheduleBrand);
document.fonts.ready.then(scheduleBrand);

const language = document.querySelector(".language");
function syncLocation() {
  language.hash = location.hash;
}
syncLocation();
window.addEventListener("hashchange", syncLocation);

const menu = document.querySelector(".menu-toggle");
const expanded = () => menu.getAttribute("aria-expanded") === "true";
const closeMenu = () => menu.setAttribute("aria-expanded", "false");

menu.hidden = false;
menu.addEventListener("click", () => menu.setAttribute("aria-expanded", String(!expanded())));
header.addEventListener("keydown", event => {
  if (expanded() && event.key === "Escape") {
    closeMenu();
    menu.focus();
  }
});
document.addEventListener("click", event => {
  if (!menu.contains(event.target)) closeMenu();
});
document.addEventListener("focusin", event => {
  if (!header.contains(event.target)) closeMenu();
});
