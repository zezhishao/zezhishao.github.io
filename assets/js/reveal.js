// Continue the introduction's entrance as each row first reaches the viewport.
(() => {
  if (!("IntersectionObserver" in window) || matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const search = document.getElementById("bibsearch");
  let firstBatch = true;
  const observer = new IntersectionObserver(entries => {
    const introDelay = firstBatch && !scrollY && !location.hash ? 410 : 0;
    firstBatch = false;
    let row = 0;
    for (const { target, isIntersecting } of entries) {
      if (!isIntersecting) continue;
      observer.unobserve(target);
      if (search?.value && target.closest("#papers")) {
        target.classList.remove("reveal-pending");
        continue;
      }
      // Stagger only the visible batch, keeping each CV label with its description.
      const delay = introDelay + Math.min(row, 5) * 35;
      target.style.setProperty("--reveal-delay", delay + "ms");
      target.classList.replace("reveal-pending", "reveal-shown");
      if (target.tagName !== "DT") row++;
    }
  }, { rootMargin: "0px 0px 12px" });

  document.querySelectorAll(`
    .home > section:not(.biography) > .section-title, .home .news, .cv-rows > *,
    #publications .section-heading, #publications .publication-legend, .bibliography > li,
    #papers .list-tools, #papers .list-heading, .paper-list > li, .visitor-count, .footer-line
  `).forEach(element => {
    observer.observe(element);
    element.classList.add("reveal-pending");
  });
})();
