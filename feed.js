const homeNotes = document.currentScript.dataset.homeNotes;
if (homeNotes !== undefined) {
  const noteAnchors = new Set(homeNotes ? ["feed", "notes", ...homeNotes.split(" ")] : []);
  const productAnchors = new Set(["research-walkthrough", "method-title"]);
  function followMovedSection() {
    const section = window.location.hash.slice(1);
    if (productAnchors.has(section)) window.location.replace("products/" + window.location.hash);
    else if (noteAnchors.has(section)) window.location.replace("research/" + window.location.hash);
  }
  followMovedSection();
  window.addEventListener("hashchange", followMovedSection);
}

const filters = document.querySelector("#filters");
const notes = [...document.querySelectorAll("#notes [data-category]")];
const empty = document.querySelector("#empty");

if (filters && empty && notes.length > 0) {
  const buttons = [...filters.querySelectorAll("button")];
  function showCategory(category) {
    for (const filter of buttons) {
      filter.setAttribute("aria-pressed", String(filter.dataset.filter === category));
    }
    for (const note of notes) {
      note.hidden = category !== "all" && note.dataset.category !== category;
    }
    empty.hidden = notes.some((note) => !note.hidden);
  }

  function revealLinkedNote() {
    const target = document.getElementById(location.hash.slice(1));
    if (target?.hidden && notes.includes(target)) {
      showCategory("all");
      target.scrollIntoView();
    }
  }

  window.addEventListener("hashchange", revealLinkedNote);
  window.addEventListener("pageshow", revealLinkedNote);
  filters.hidden = false;
  filters.addEventListener("click", (event) => {
    const button = event.target.closest("button[data-filter]");
    if (button) showCategory(button.dataset.filter);
  });
}
