// Runs in <head> so the first paint uses the selected theme.
function initTheme() {
  const root = document.documentElement;
  const systemDark = matchMedia("(prefers-color-scheme: dark)");
  const motion = matchMedia("screen and (prefers-reduced-motion: no-preference)");
  const themeModes = ["system", "light", "dark"];
  let setting = root.lang === "zh-CN" ? "light" : "system";
  try {
    const saved = localStorage.getItem("theme");
    if (themeModes.includes(saved)) setting = saved;
  } catch {
    // Keep the default for this language.
  }

  function palette() {
    return setting === "system" ? (systemDark.matches ? "dark" : "light") : setting;
  }

  // Read the latest preference even if another click arrived during capture.
  function applyTheme() {
    const theme = palette();
    root.dataset.themeSetting = setting;
    if (root.dataset.theme === theme) return;
    root.dataset.theme = theme;
    for (const mode of ["light", "dark"]) {
      document.getElementById("highlight_theme_" + mode).media = mode === theme ? "" : "none";
    }
  }

  function updateTheme() {
    if (root.dataset.theme && root.dataset.theme !== palette() &&
        motion.matches && !document.hidden && document.startViewTransition) {
      // A second click can cancel the first capture. Its update still runs.
      document.startViewTransition(applyTheme).ready.catch(error => {
        if (error.name !== "AbortError") console.warn("Theme transition skipped", error);
      });
    } else {
      applyTheme();
    }
  }

  function setThemeSetting(value) {
    setting = value;
    try {
      localStorage.setItem("theme", setting);
    } catch {
      // Theme changes still work when the browser blocks storage.
    }
    updateTheme();
  }

  setThemeSetting(setting);
  systemDark.addEventListener("change", () => {
    if (setting === "system") updateTheme();
  });
  document.addEventListener("DOMContentLoaded", () => {
    if (!document.startViewTransition) root.classList.add("theme-fade");
    document.getElementById("light-toggle").addEventListener("click", () => {
      const index = themeModes.indexOf(setting);
      setThemeSetting(themeModes[(index + 1) % themeModes.length]);
    });
  });
}
