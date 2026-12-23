(() => {
  const title = document.querySelector("main > h1");
  const headings = [...document.querySelectorAll("main > h2[id]")];
  if (!title || !headings.length) return;

  const nav = document.createElement("nav");
  nav.className = "lesson-toc";
  nav.setAttribute("aria-label", "On this page");
  const toc = document.createElement("details");
  toc.innerHTML = "<summary>On this page</summary><strong>On this page</strong>";
  nav.append(toc);
  const links = headings.map(heading => {
    const link = document.createElement("a");
    link.href = "#" + heading.id;
    link.textContent = heading.textContent.trim();
    toc.append(link);
    return link;
  });
  title.after(nav);

  const wide = window.matchMedia("(min-width: 80rem)");
  let current;
  function highlight() {
    if (!wide.matches) return;
    let index = headings.findLastIndex(h => h.getBoundingClientRect().top <= 64);
    // Multiple headings can share the same scroll position at the end.
    if (window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 1) {
      const target = headings.findIndex(h => h.matches(":target") && h.getBoundingClientRect().top >= 0);
      index = target < 0 ? links.length - 1 : target;
    }
    if (current === links[index]) return;
    current?.removeAttribute("aria-current");
    current = links[index];
    current?.setAttribute("aria-current", "location");
  }

  function layout() {
    document.body.classList.toggle("has-toc-sidebar", wide.matches);
    toc.open = wide.matches;
    highlight();
  }
  nav.addEventListener("click", event => {
    if (!wide.matches && event.target.closest("a")) toc.open = false;
  });
  wide.addEventListener("change", layout);
  window.addEventListener("hashchange", highlight);
  window.addEventListener("scroll", highlight, { passive: true });
  window.addEventListener("resize", highlight);
  layout();
})();
