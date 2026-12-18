// Follow the same Lorenz orbit, projection and viewBox as the static engraving.
(() => {
  const toggle = document.querySelector(".attractor");
  if (!toggle || !("IntersectionObserver" in window)) return;
  const canvas = toggle.querySelector("canvas");
  const context = canvas.getContext("2d");
  if (!context) return;

  // Runge–Kutta with a fixed time step, independent of display refresh rate.
  const velocity = ([x, y, z]) => [10 * (y - x), x * (28 - z) - y, x * y - (8 * z) / 3];
  const advance = (p, d, t) => p.map((x, i) => x + d[i] * t);
  function integrate(p, dt) {
    const a = velocity(p);
    const b = velocity(advance(p, a, dt / 2));
    const c = velocity(advance(p, b, dt / 2));
    const d = velocity(advance(p, c, dt));
    return p.map((x, i) => x + (dt / 6) * (a[i] + 2 * b[i] + 2 * c[i] + d[i]));
  }
  function orbit() {
    let p = [0.1, 0, 0];
    const points = [];
    for (let i = -3200; i < 7370; i++) {
      if (i >= 0) {
        const [x, y, z] = p;
        points.push([190 + 6 * (x + 0.63 * y), 277 - 5.8 * z - 0.9 * x]);
      }
      p = integrate(p, 0.005);
    }
    return points;
  }

  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const zh = document.documentElement.lang === "zh-CN";
  let paused = reduced.matches;
  let points, frame, visible = false, time = 0, last = 0;

  // A soft, transparent ink wash. Cache it once per theme instead of blurring the whole canvas.
  const brush = document.createElement("canvas");
  brush.width = brush.height = 48;
  function tintBrush() {
    const ink = brush.getContext("2d");
    const falloff = ink.createRadialGradient(24, 24, 0, 24, 24, 24);
    falloff.addColorStop(0, "rgba(0,0,0,1)");
    falloff.addColorStop(0.24, "rgba(0,0,0,0.68)");
    falloff.addColorStop(0.56, "rgba(0,0,0,0.15)");
    falloff.addColorStop(1, "rgba(0,0,0,0)");
    ink.globalCompositeOperation = "copy";
    ink.fillStyle = falloff;
    ink.fillRect(0, 0, 48, 48);
    ink.globalCompositeOperation = "source-in";
    // Cache the target theme color, even while the page is transitioning between themes.
    ink.fillStyle = getComputedStyle(toggle).getPropertyValue("--global-theme-color").trim();
    ink.fillRect(0, 0, 48, 48);
  }

  function paint() {
    points ||= orbit();
    const w = canvas.width, h = canvas.height;
    const scale = Math.min(w / 391, h / 256);
    // Soft trails can spill beyond the projected viewBox into the canvas margins.
    context.resetTransform();
    context.clearRect(0, 0, w, h);
    context.setTransform(scale, 0, 0, scale, (w - 391 * scale) / 2, (h - 256 * scale) / 2);
    // Subsample the continuous path and taper both ends of each wisp.
    for (let i = 0; i < 52; i++) {
      const head = (i * 997 + time * (0.035 + (i % 5) * 0.007)) % points.length;
      const fade = Math.min(1, head / 90, (points.length - head) / 90);
      const size = 10 + (i % 4) * 3.5;
      const length = 14 + (i % 3) * 7;
      for (let j = 0; j < length && j <= head; j++) {
        const t = head - j, k = Math.floor(t);
        const [x, y] = points[k];
        const [nx, ny] = points[k + 1] || points[k];
        const weight = (1 - j / length) * Math.min(1, (j + 1) / 4);
        const radius = size * (0.35 + 0.65 * weight) / 2;
        context.globalAlpha = fade * weight * 0.46;
        context.drawImage(brush, x + (nx - x) * (t - k) - radius,
          y + (ny - y) * (t - k) - radius, 2 * radius, 2 * radius);
      }
    }
  }

  function animate(now) {
    if (now - last >= 1000 / 30 - 1) {
      time += Math.min(75, now - last);
      last = now;
      paint();
    }
    frame = requestAnimationFrame(animate);
  }

  function sync() {
    cancelAnimationFrame(frame);
    toggle.setAttribute("aria-pressed", String(!paused));
    toggle.title = zh ? (paused ? "播放洛伦兹吸引子动画" : "暂停洛伦兹吸引子动画")
                      : (paused ? "Play Lorenz attractor" : "Pause Lorenz attractor");
    if (!visible || document.hidden || !canvas.clientWidth) return;
    tintBrush();
    const ratio = Math.min(Math.max(devicePixelRatio, 2), 3);
    canvas.width = Math.round(canvas.clientWidth * ratio);
    canvas.height = Math.round(canvas.clientHeight * ratio);
    paint();
    if (!paused) {
      last = performance.now();
      frame = requestAnimationFrame(animate);
    }
  }

  toggle.addEventListener("click", () => { paused = !paused; sync(); });
  reduced.addEventListener("change", () => { paused = reduced.matches; sync(); });
  document.addEventListener("visibilitychange", sync);
  new ResizeObserver(sync).observe(toggle);
  new MutationObserver(sync).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; sync(); }).observe(toggle);
  toggle.hidden = false;
})();
