(() => {
  const progress = document.getElementById("progress");
  if (!progress) return;
  const links = [...document.querySelectorAll('.site-links a[href^="#"]')];
  const language = document.querySelector(".language-switch");
  const sections = [...document.querySelectorAll(".home[id], .home > section[id]")];
  let pending = false;
  let current;

  function update() {
    pending = false;
    const range = document.documentElement.scrollHeight - innerHeight;
    const fraction = range > 0 ? Math.min(1, Math.max(0, scrollY / range)) : 0;
    progress.value = fraction;
    if (!links.length) return;

    const offset = Math.max(95, innerHeight * 0.3);
    let section = sections.findLast(el => el.getBoundingClientRect().top <= offset) || sections[0];
    if (fraction >= 0.9999) {
      // The last few targets can share a single viewport on large screens.
      const target = sections.find(el => "#" + el.id === location.hash);
      section = target && target.getBoundingClientRect().top >= 48 ? target : sections.at(-1);
    }
    if (current === section) return;
    current = section;
    const parent = { papers: "publications", opensource: "projects", news: "top", experience: "top" };
    const destination = "#" + (parent[section.id] || section.id);
    links.forEach(link => {
      if (link.hash === destination) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
    language.hash = section.id === "top" ? "" : section.id;
  }

  function queueUpdate() {
    if (!pending) requestAnimationFrame(update);
    pending = true;
  }
  window.addEventListener("scroll", queueUpdate, { passive: true });
  window.addEventListener("resize", queueUpdate);
  window.addEventListener("hashchange", queueUpdate);
  new ResizeObserver(queueUpdate).observe(document.body);

  // A deep link should open at its destination, even if web fonts change the page height.
  const initial = location.hash;
  document.fonts.ready.then(() => {
    if (links.length && initial && location.hash === initial && performance.getEntriesByType("navigation")[0]?.type === "navigate") {
      document.getElementById(initial.slice(1))?.scrollIntoView({ behavior: "instant" });
    }
    document.documentElement.classList.add("navigation-ready");
    update();
  });
  update();
})();
