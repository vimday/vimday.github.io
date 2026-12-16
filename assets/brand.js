const header = document.querySelector(".site-header");
const brand = header.querySelector(".brand");
const stage = document.querySelector(".stage");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const contents = document.querySelector(".report-toc");
const sections = [...document.querySelectorAll(".report-toc a")].map(link => ({
  link,
  heading: document.getElementById(link.hash.slice(1)),
}));
let currentSection;
let frame;
let lastProgress;
let lastSpread;
let lastInset;

function trackSection() {
  // Match scroll-padding with a little clearance for headings at the top edge.
  const edge = header.offsetHeight + 32;
  let current;
  for (const { link, heading } of sections) {
    if (heading.getBoundingClientRect().top > edge) break;
    current = link;
  }
  if (current === currentSection) return;
  currentSection?.removeAttribute("aria-current");
  current?.setAttribute("aria-current", "location");
  currentSection = current;
  // Keep the marker visible in long tables of contents without moving the page.
  if (current && contents.scrollHeight > contents.clientHeight) {
    const link = current.getBoundingClientRect();
    const pane = contents.getBoundingClientRect();
    if (link.top < pane.top) contents.scrollTop -= pane.top - link.top + 8;
    else if (link.bottom > pane.bottom) contents.scrollTop += link.bottom - pane.bottom + 8;
  }
}

function renderPage() {
  frame = undefined;
  const y = window.scrollY;
  if (sections.length) trackSection();
  if (stage) {
    const bounds = stage.getBoundingClientRect();
    const distance = Math.max(1, bounds.top + y - header.offsetHeight);
    const spread = reducedMotion.matches ? 0 : Math.min(1, Math.max(0, y / distance));
    // Keep the sole control within reach when the frame extends below the fold.
    const inset = Math.max(0, Math.round(bounds.bottom - window.innerHeight));
    if (inset !== lastInset) {
      stage.style.setProperty("--below-fold", inset + "px");
      lastInset = inset;
    }
    if (lastSpread !== spread) {
      stage.style.setProperty("--spread", spread * spread * (3 - 2 * spread));
      lastSpread = spread;
    }
  }
  header.classList.toggle("scrolled", y > 1);
  const progress = reducedMotion.matches ? 0 : Math.min(1, Math.max(0, (y - 8) / 72));
  if (progress === lastProgress) return;
  lastProgress = progress;
  brand.style.setProperty("--brand-progress", progress);
}

function scheduleRender() {
  frame ??= window.requestAnimationFrame(renderPage);
}

renderPage();
window.addEventListener("scroll", scheduleRender, { passive: true });
window.addEventListener("pageshow", scheduleRender);
window.addEventListener("resize", scheduleRender);
reducedMotion.addEventListener("change", scheduleRender);
document.fonts.ready.then(scheduleRender);

const language = document.querySelector(".footer .language");
function syncLocation() {
  language.hash = document.getElementById(location.hash.slice(1)) ? location.hash : "";
}
syncLocation();
window.addEventListener("hashchange", syncLocation);
window.addEventListener("pageshow", syncLocation);

const menu = header.querySelector(".menu-toggle");
const expanded = () => menu.getAttribute("aria-expanded") === "true";
function closeMenu() {
  if (expanded()) menu.setAttribute("aria-expanded", "false");
}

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
matchMedia("(max-width: 49rem)").addEventListener("change", closeMenu);
window.addEventListener("pagehide", closeMenu);
