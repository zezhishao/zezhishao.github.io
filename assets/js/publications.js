// Hint at offscreen news even when the system hides its scrollbars.
const news = document.querySelector("#news .news");
if (news) {
  function updateEdges() {
    news.classList.toggle("can-scroll-up", news.scrollTop > 1);
    news.classList.toggle("can-scroll-down", news.scrollTop + news.clientHeight < news.scrollHeight - 1);
  }
  news.addEventListener("scroll", updateEdges, { passive: true });
  new ResizeObserver(updateEdges).observe(news);
  document.fonts.ready.then(updateEdges);
}

// Each paper has its own mutually exclusive abstract and citation panels.
document.querySelectorAll(".paper .links button[aria-controls]").forEach((button) => {
  button.addEventListener("click", () => {
    const expand = button.getAttribute("aria-expanded") === "false";
    button.closest(".links").querySelectorAll("button[aria-controls]").forEach((control) => {
      const show = expand && control === button;
      control.setAttribute("aria-expanded", String(show));
      document.getElementById(control.getAttribute("aria-controls")).hidden = !show;
    });
  });
});

document.querySelectorAll(".paper .copy").forEach((button) => {
  const code = button.closest("figure").querySelector("code");
  const icon = button.querySelector("i");
  let reset;
  button.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(code.textContent.trim());
      icon.className = "fa-solid fa-clipboard-check";
      clearTimeout(reset);
      reset = setTimeout(() => { icon.className = "fa-solid fa-clipboard"; }, 2500);
    } catch {
      // Leave the citation selected for manual copying if clipboard access is unavailable.
      window.getSelection()?.selectAllChildren(code);
    }
  });
});
