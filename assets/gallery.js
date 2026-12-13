// App page preview gallery: a scroll-snap strip of cards, status dots (the current dot
// stretches into a pill that fills as the slide plays) and a play/pause button.
// Without JavaScript it is still a plain, swipeable strip.
(() => {
  const SLIDE_MS = 5000;
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

  document.querySelectorAll("[data-gallery]").forEach((gallery) => {
    const track = gallery.querySelector(".gallery-track");
    const slides = [...track.children];
    const dots = [...gallery.querySelectorAll(".gallery-dot")];
    const toggle = gallery.querySelector(".gallery-toggle");
    if (slides.length < 2) { gallery.classList.add("single"); return; }

    let current = 0;
    let playing = !reduceMotion;   // the user's choice (play/pause button)
    let onScreen = true;           // gallery visible and tab not hidden
    let elapsed = 0;               // ms of the current slide already shown
    let started = 0;               // when the clock last resumed
    let frame = 0;
    let running = false;           // the clock is actually ticking
    let programmatic = 0;          // ignore scroll events caused by goTo

    const setProgress = (p) => gallery.style.setProperty("--progress", p.toFixed(4));

    const stopClock = () => {
      if (!running) return;
      elapsed += performance.now() - started;
      cancelAnimationFrame(frame);
      running = false;
    };
    const startClock = () => {
      if (running || !playing || !onScreen) return;
      started = performance.now();
      running = true;
      frame = requestAnimationFrame(tick);
    };
    function tick(now) {
      if (!running) return;
      const p = Math.min(1, (elapsed + now - started) / SLIDE_MS);
      setProgress(p);
      if (p >= 1) { goTo((current + 1) % slides.length); return; }
      frame = requestAnimationFrame(tick);
    }

    const setCurrent = (i) => {
      current = i;
      slides.forEach((s, n) => s.classList.toggle("current", n === i));
      dots.forEach((d, n) => {
        d.classList.toggle("current", n === i);
        d.setAttribute("aria-selected", n === i ? "true" : "false");
        d.tabIndex = n === i ? 0 : -1;
      });
    };

    function goTo(i, smooth = true) {
      const slide = slides[i];
      programmatic = performance.now();
      track.scrollTo({
        left: slide.offsetLeft - (track.clientWidth - slide.clientWidth) / 2,
        behavior: smooth && !reduceMotion ? "smooth" : "auto",
      });
      setCurrent(i);
      stopClock();
      elapsed = 0;
      setProgress(0);
      startClock();
    }

    const setPlaying = (on) => {
      playing = on;
      gallery.classList.toggle("paused", !on);
      toggle.setAttribute("aria-label", on ? "Pause gallery" : "Play gallery");
      if (on) startClock(); else stopClock();
    };

    dots.forEach((dot, i) => dot.addEventListener("click", (e) => { e.preventDefault(); goTo(i); }));
    gallery.querySelector(".gallery-dots").addEventListener("keydown", (e) => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (!step) return;
      e.preventDefault();
      const next = (current + step + slides.length) % slides.length;
      goTo(next);
      dots[next].focus();
    });
    toggle.addEventListener("click", () => setPlaying(!playing));

    // A manual swipe or scroll selects the card nearest the centre and pauses autoplay.
    let settle = 0;
    track.addEventListener("scroll", () => {
      if (performance.now() - programmatic < 900) return;
      clearTimeout(settle);
      settle = setTimeout(() => {
        const mid = track.scrollLeft + track.clientWidth / 2;
        const dist = (s) => Math.abs(s.offsetLeft + s.clientWidth / 2 - mid);
        const best = slides.reduce((b, s, n) => (dist(s) < dist(slides[b]) ? n : b), 0);
        setPlaying(false);
        setCurrent(best);
        elapsed = 0;
        setProgress(0);
      }, 140);
    }, { passive: true });

    // Only count time while the gallery is on screen and the tab is visible.
    let inView = true;
    const updateOnScreen = () => {
      onScreen = inView && !document.hidden;
      if (onScreen) startClock(); else stopClock();
    };
    new IntersectionObserver(([entry]) => { inView = entry.isIntersecting; updateOnScreen(); },
      { threshold: 0.3 }).observe(gallery);
    document.addEventListener("visibilitychange", updateOnScreen);

    gallery.classList.add("ready");
    setPlaying(playing);
    goTo(0, false);
  });
})();
