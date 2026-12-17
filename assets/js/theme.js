// Runs in <head> so the first paint uses the selected theme.
const systemDark = window.matchMedia("(prefers-color-scheme: dark)");
const themeModes = ["system", "light", "dark"];

function applyTheme() {
  const root = document.documentElement;
  const setting = root.dataset.themeSetting;
  const theme = setting === "system" ? (systemDark.matches ? "dark" : "light") : setting;
  root.dataset.theme = theme;
  for (const mode of ["light", "dark"]) {
    document.getElementById("highlight_theme_" + mode).media = mode === theme ? "" : "none";
  }
}

function setThemeSetting(setting) {
  document.documentElement.dataset.themeSetting = setting;
  try {
    localStorage.setItem("theme", setting);
  } catch {
    // Theme changes still work when the browser blocks storage.
  }
  applyTheme();
}

function initTheme() {
  const root = document.documentElement;
  let initial = root.lang === "zh-CN" ? "light" : "system";
  try {
    const saved = localStorage.getItem("theme");
    if (themeModes.includes(saved)) initial = saved;
  } catch {
    // Keep the default for this language.
  }
  setThemeSetting(initial);
  systemDark.addEventListener("change", applyTheme);
  document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("light-toggle").addEventListener("click", () => {
      const index = themeModes.indexOf(root.dataset.themeSetting);
      setThemeSetting(themeModes[(index + 1) % themeModes.length]);
    });
  });
}
