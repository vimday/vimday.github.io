const brand = document.querySelector(".site-header .brand");
let frame;
let lastProgress;

function renderBrand() {
  frame = undefined;
  const progress = Math.min(1, Math.max(0, (window.scrollY - 8) / 72));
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

const menu = document.querySelector(".menu-toggle");
const header = menu.closest("header");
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
