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
