const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const script = fs.readFileSync(path.join(__dirname, "../assets/hero-motion.js"), "utf8");

function createMediaQuery(matches) {
  const listeners = new Set();
  return {
    matches,
    addEventListener(event, listener) {
      if (event === "change") listeners.add(listener);
    },
    setMatches(value) {
      this.matches = value;
      for (const listener of listeners) listener({ matches: value });
    },
  };
}

function runMotionScript({ reduced = false, compact = false, bounds = { top: 0, bottom: 500 } } = {}) {
  const media = {
    reduced: createMediaQuery(reduced),
    compact: createMediaQuery(compact),
  };
  const art = { style: { transform: "" } };
  const hero = { getBoundingClientRect: () => bounds };
  art.closest = (selector) => selector === ".hero--art" ? hero : null;

  const listeners = new Map();
  const frames = new Map();
  let nextFrame = 0;
  const window = {
    innerHeight: 900,
    scrollY: 0,
    matchMedia: (query) => query.includes("prefers-reduced-motion") ? media.reduced : media.compact,
    addEventListener(event, listener) {
      listeners.set(event, listener);
    },
    requestAnimationFrame(callback) {
      const id = ++nextFrame;
      frames.set(id, callback);
      return id;
    },
    cancelAnimationFrame(id) {
      frames.delete(id);
    },
  };
  const document = {
    documentElement: { clientHeight: 900 },
    querySelector: (selector) => selector === ".hero-art" ? art : null,
  };

  vm.runInNewContext(script, { document, window });

  const flushFrames = () => {
    const pending = [...frames.values()];
    frames.clear();
    for (const callback of pending) callback();
  };

  return { art, frames, listeners, media, window, flushFrames };
}

test("desktop scroll movement is frame-batched and capped at 32 pixels", () => {
  const motion = runMotionScript();
  motion.flushFrames();

  motion.window.scrollY = 250;
  motion.listeners.get("scroll")();
  motion.listeners.get("scroll")();
  assert.equal(motion.frames.size, 1, "multiple scroll events should queue one frame");
  motion.flushFrames();
  assert.equal(motion.art.style.transform, "translate3d(0, -10px, 0)");

  motion.window.scrollY = 5000;
  motion.listeners.get("scroll")();
  motion.flushFrames();
  assert.equal(motion.art.style.transform, "translate3d(0, -32px, 0)");
});

test("compact layouts and reduced-motion preferences disable scroll movement", () => {
  const compact = runMotionScript({ compact: true });
  assert.equal(compact.frames.size, 0);
  compact.listeners.get("scroll")();
  assert.equal(compact.frames.size, 0);

  const reduced = runMotionScript({ reduced: true });
  assert.equal(reduced.frames.size, 0);
  reduced.listeners.get("scroll")();
  assert.equal(reduced.frames.size, 0);
});

test("changing motion preferences clears movement and re-enables it when allowed", () => {
  const motion = runMotionScript();
  motion.flushFrames();
  motion.window.scrollY = 300;
  motion.listeners.get("scroll")();
  motion.flushFrames();
  assert.equal(motion.art.style.transform, "translate3d(0, -12px, 0)");

  motion.media.reduced.setMatches(true);
  assert.equal(motion.art.style.transform, "");
  motion.listeners.get("scroll")();
  assert.equal(motion.frames.size, 0);

  motion.media.reduced.setMatches(false);
  assert.equal(motion.frames.size, 1);
  motion.flushFrames();
  assert.equal(motion.art.style.transform, "translate3d(0, -12px, 0)");
});

test("scrolling outside the hero does not schedule animation frames", () => {
  const motion = runMotionScript({ bounds: { top: -600, bottom: -100 } });
  assert.equal(motion.frames.size, 0);
  motion.listeners.get("scroll")();
  assert.equal(motion.frames.size, 0);
});