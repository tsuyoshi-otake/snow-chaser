// Shared helpers: the game keeps its state in top-level bindings (game, step,
// reset, ...), so tests drive the simulation directly through page.evaluate.
import { expect } from '@playwright/test';

/** Open the game, wait until every sprite has loaded, and collect page errors. */
export async function openGame(page) {
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto('./');
  await page.waitForFunction(() => assetsReady === true);
  await page.evaluate(() => {
    try { localStorage.removeItem('snow-chaser-scores'); } catch (e) { /* ignore */ }
    game.scores = { ss: [], fs: [], gs: [] };
  });
  return errors;
}

/**
 * Fresh run, paused so that only explicit step() calls advance the game.
 * Math.random is seeded so every run is reproducible, and random obstacles
 * are switched off unless { spawns: true }.
 */
export async function setup(page, overrides = {}, { spawns = false, seed = 1 } = {}) {
  await page.evaluate(({ o, spawns, seed }) => {
    let s = seed >>> 0;                           // mulberry32
    Math.random = () => {
      s = (s + 0x6D2B79F5) >>> 0;
      let t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    if (!window.__spawnActor) window.__spawnActor = spawnActor;
    spawnActor = spawns ? window.__spawnActor : () => {};
    reset();
    game.state = 'ski';
    game.paused = true;
    Object.assign(game, o);
  }, { o: overrides, spawns, seed });
}

/** Advance n game ticks (40 ms each) and return a snapshot of the state. */
export async function steps(page, n = 1) {
  return page.evaluate(n => {
    for (let i = 0; i < n; i++) step();
    return {
      px: game.px, py: game.py, f: game.f, vx: game.vx, vy: game.vy,
      course: game.course, style: game.style, inAir: game.inAir,
      passed: game.gatesPassed, missed: game.gateMissed,
    };
  }, n);
}

/** Ski down (frame 0, full speed) until y passes `y`, optionally pinning x. */
export async function skiTo(page, y, x) {
  return page.evaluate(({ y, x }) => {
    let guard = 0;
    while (game.py < y && guard++ < 5000) {
      if (x !== undefined) game.px = x;
      step();
    }
    return { px: game.px, py: game.py, course: game.course,
             passed: game.gatesPassed, missed: game.gateMissed };
  }, { y, x });
}

/** Place an entity right below the skier and return its index. */
export async function putAhead(page, entity, dy = 6) {
  return page.evaluate(({ entity, dy }) => {
    game.entities.push({ ...entity, x: game.px, y: game.py + dy });
    return game.entities.length - 1;
  }, { entity, dy });
}

export function expectNoErrors(errors) {
  expect(errors, errors.join('\n')).toEqual([]);
}
