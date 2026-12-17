// MapMyVisitors inserts its globe before window.load and reveals it on scroll.
// If its globe or CDN dependency was blocked, keep the original flat map.
window.addEventListener("load", () => {
  const globe = document.getElementById("mmvst_globe");
  const container = globe?.parentElement;
  if (!container || container.querySelector(".mmvst_inner")) return;

  const map = document.createElement("script");
  const url = new URL(globe.src);
  url.pathname = "/map.js";
  url.searchParams.set("t", "n");
  url.searchParams.set("cl", "ffffff");
  url.searchParams.set("w", "a");
  map.id = "mapmyvisitors";
  map.src = url.href;
  map.onerror = () => { container.hidden = true; };
  globe.replaceWith(map);
}, { once: true });
