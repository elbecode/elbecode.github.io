(() => {
  const art = document.querySelector(".hero-art");
  const hero = art && art.closest(".hero--art");
  if (!art || !hero || typeof window.matchMedia !== "function") return;

  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const compactLayout = window.matchMedia("(max-width: 800px)");
  const maxOffset = 32;
  let frame = null;

  const clearTransform = () => {
    art.style.transform = "";
  };

  const isDisabled = () => reducedMotion.matches || compactLayout.matches;

  const isVisible = () => {
    const bounds = hero.getBoundingClientRect();
    const viewportHeight = window.innerHeight || document.documentElement.clientHeight;
    return bounds.bottom > 0 && bounds.top < viewportHeight;
  };

  const update = () => {
    frame = null;
    if (isDisabled() || !isVisible()) {
      clearTransform();
      return;
    }

    const offset = Math.min(maxOffset, Math.round(window.scrollY * 0.04));
    art.style.transform = offset ? `translate3d(0, -${offset}px, 0)` : "";
  };

  const scheduleUpdate = () => {
    if (frame !== null) return;
    if (isDisabled() || !isVisible()) {
      clearTransform();
      return;
    }
    frame = window.requestAnimationFrame(update);
  };

  const onPreferenceChange = () => {
    if (isDisabled()) {
      if (frame !== null) window.cancelAnimationFrame(frame);
      frame = null;
      clearTransform();
      return;
    }
    scheduleUpdate();
  };

  const subscribe = (query) => {
    if (typeof query.addEventListener === "function") {
      query.addEventListener("change", onPreferenceChange);
    } else if (typeof query.addListener === "function") {
      query.addListener(onPreferenceChange);
    }
  };

  window.addEventListener("scroll", scheduleUpdate, { passive: true });
  subscribe(reducedMotion);
  subscribe(compactLayout);
  scheduleUpdate();
})();