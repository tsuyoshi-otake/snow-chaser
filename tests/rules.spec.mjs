// Game rules, checked against the original SkiFree behaviour
// (yuv422/skifree_decomp): courses, gates, style points, high scores,
// the yeti and the turbo key, and the small collision events.
import { test, expect } from '@playwright/test';
import { openGame, setup, steps, skiTo, putAhead, expectNoErrors } from './helpers.mjs';

test.describe('loading', () => {
  test('starts cleanly with every sprite loaded', async ({ page }) => {
    const missing = [];
    page.on('response', r => { if (r.status() >= 400 && r.url().includes('/snow-chaser/')) missing.push(r.url()); });
    const errors = await openGame(page);
    const loaded = await page.evaluate(() =>
      BITMAP_IDS.filter(id => BITMAPS[id].complete && BITMAPS[id].naturalWidth > 0).length);
    expect(loaded).toBe(89);
    expect(await page.title()).toBe('snow-chaser — a SkiFree homage');
    expect(await page.locator('#titlebar span').textContent()).toBe('snow-chaser');
    expect(missing).toEqual([]);
    expectNoErrors(errors);
  });

});

test.describe('high-DPI screens', () => {
  test.use({ deviceScaleFactor: 2, viewport: { width: 800, height: 600 } });
  test('canvas backing store follows devicePixelRatio', async ({ page }) => {
    await openGame(page);
    const size = await page.evaluate(() => [canvas.width, canvas.height, W, H]);
    expect(size).toEqual([1600, 1200, 800, 600]);
  });
});

test.describe('courses and gates', () => {
  test('crossing the start line inside a lane starts that course', async ({ page }) => {
    await openGame(page);
    for (const [x, course] of [[-448, 'ss'], [0, 'fs'], [416, 'gs']]) {
      await setup(page, { px: x, py: 600, vy: 16, f: 0 });
      expect((await steps(page, 4)).course).toBe(course);
    }
  });

  test('entering a lane from the side below the start line does not start a course', async ({ page }) => {
    await openGame(page);
    await setup(page, { px: -448, py: 3000, vy: 16, f: 0 });
    expect((await steps(page, 20)).course).toBe('none');
  });

  test('skiing straight down the middle of the slalom misses every gate', async ({ page }) => {
    await openGame(page);
    await setup(page, { px: -448, py: 600, vy: 16, f: 0 });
    const r = await skiTo(page, 2000, -448);
    expect(r).toMatchObject({ course: 'ss', passed: 0, missed: 4 });
  });

  test('red flags are passed on their left, blue flags on their right', async ({ page }) => {
    await openGame(page);
    await setup(page, { px: -448, py: 600, vy: 16, f: 0 });
    // gates: red x=-496 @960, blue x=-400 @1280, red @1600, blue @1920
    for (const [y, x] of [[980, -520], [1300, -376], [1620, -520], [1940, -376]]) await skiTo(page, y, x);
    const r = await steps(page, 0);
    expect(r).toMatchObject({ passed: 4, missed: 0 });
  });

  test('a missed gate costs 5 seconds', async ({ page }) => {
    await openGame(page);
    await setup(page, { px: -448, py: 600, vy: 16, f: 0 });
    await skiTo(page, 700, -448);
    const t0 = await page.evaluate(() => game.courseT0);
    await skiTo(page, 1000, -448);              // straight past the first (red) flag
    expect(await page.evaluate(() => game.courseT0)).toBeCloseTo(t0 - 5, 6);
  });
});

test.describe('style points and high scores', () => {
  test('style points only count on the free style course', async ({ page }) => {
    await openGame(page);
    await setup(page, { px: -1000, py: 3000, vy: 16, f: 0 });
    await page.evaluate(() => crash());
    expect(await page.evaluate(() => game.style)).toBe(0);
    await setup(page, { px: 0, py: 600, vy: 16, f: 0 });
    await steps(page, 4);
    await page.evaluate(() => crash());
    expect(await page.evaluate(() => game.style)).toBe(-32);
  });

  test('slalom ranks by time, free style by the points of the run; both persist', async ({ page }) => {
    await openGame(page);
    for (const t of [52, 41.5, 47]) {
      await setup(page, { px: -448, py: 600, vy: 16, f: 0 });
      await steps(page, 4);
      await page.evaluate(t => { game.nextGate = null; game.courseT0 = game.elapsed - t; game.py = 8630; }, t);
      await steps(page, 2);
    }
    let s = await page.evaluate(() => ({ ss: game.scores.ss.map(e => e.v), f: game.f, show: game.showScores }));
    expect(s.ss.length).toBe(3);
    expect(s.ss).toEqual([...s.ss].sort((a, b) => a - b));
    expect(s.ss[0]).toBeGreaterThanOrEqual(41.5);
    expect(s.ss[0]).toBeLessThan(41.7);
    expect(s.show).toBe(true);
    expect(s.f).toBe(3);                          // turned across the hill at the finish

    await setup(page, { px: 0, py: 600, vy: 16, f: 0 });
    await steps(page, 4);
    await page.evaluate(() => { addStyle(25); game.py = 16630; });
    await steps(page, 2);
    expect(await page.evaluate(() => game.scores.fs.map(e => e.v))).toEqual([25]);

    await page.reload();
    await page.waitForFunction(() => assetsReady === true);
    s = await page.evaluate(() => ({ ss: game.scores.ss.length, fs: game.scores.fs.length }));
    expect(s).toEqual({ ss: 3, fs: 1 });
  });

  test('Delete clears the records of the course shown in the dialog', async ({ page }) => {
    await openGame(page);
    await setup(page, { px: -448, py: 600, vy: 16, f: 0 });
    await steps(page, 4);
    await page.evaluate(() => { game.nextGate = null; game.py = 8630; });
    await steps(page, 2);
    await page.evaluate(() => { game.paused = false; });
    await page.keyboard.press('Delete');
    expect(await page.evaluate(() => game.scores.ss.length)).toBe(0);
  });
});

test.describe('yeti and turbo', () => {
  test('turbo (F) doubles the distance covered per tick', async ({ page }) => {
    await openGame(page);
    await setup(page, { px: -2000, py: 2000, vy: 16, f: 0 });
    const normal = (await steps(page, 25)).py - 2000;
    await setup(page, { px: -2000, py: 2000, vy: 16, f: 0, turbo: true });
    const turbo = (await steps(page, 25)).py - 2000;
    expect(turbo).toBe(normal * 2);
  });

  test('past 2000 m the yeti catches a normal skier, but not one in turbo', async ({ page }) => {
    await openGame(page);
    const chase = async turbo => {
      await setup(page, { px: 3000, py: 32010, vy: 16, f: 0, turbo });
      return page.evaluate(() => {
        for (let i = 0; i < 300; i++) { step(); if (game.yeti.eating) return i; }
        return null;
      });
    };
    expect(await chase(false)).not.toBeNull();
    expect(await chase(true)).toBeNull();
  });
});

test.describe('collision events from the original', () => {
  test('a dead tree hit in the air catches fire; jumping it later is worth 1000', async ({ page }) => {
    await openGame(page);
    await setup(page, { px: 0, py: 600, vy: 16, f: 0 });
    await steps(page, 4);                          // on the free style course
    await page.evaluate(() => { game.inAir = 4; game.airMax = 4; game.f = 13; });
    // entities are placed one tick ahead: the skier moves 16 px before collisions are checked
    const i = await putAhead(page, { type: 'pine', s: 'dead' }, 18);
    await steps(page, 1);
    let r = await page.evaluate(i => ({ type: game.entities[i].type, f: game.f, style: game.style }), i);
    expect(r).toEqual({ type: 'burning', f: 17, style: 16 });

    await page.evaluate(() => { game.f = 13; game.inAir = 30; game.airMax = 30; game.vy = 16; });
    const j = await putAhead(page, { type: 'burning' }, 18);
    await steps(page, 1);
    r = await page.evaluate(j => ({ type: game.entities[j].type, style: game.style }), j);
    expect(r).toEqual({ type: 'pine', style: 16 + 1000 });
  });

  test('bumping a running dog stops it (+3); yellow snow slows you down (-16)', async ({ page }) => {
    await openGame(page);
    await setup(page, { px: 0, py: 600, vy: 16, f: 0 });
    await steps(page, 4);
    const d = await page.evaluate(() => {
      const dog = addDog(game.px, game.py + 18); dog.vx = 0; dog.vy = 0;   // stand still in the way
      game.entities.push(dog); return game.entities.length - 1;
    });
    await steps(page, 1);
    expect(await page.evaluate(d => [game.entities[d].stopped, game.style], d)).toEqual([true, 3]);

    await page.evaluate(d => { game.entities[d].x += 500; game.vy = 16; game.f = 0; }, d);   // dog out of the way
    await putAhead(page, { type: 'wee' }, 14);
    const before = await page.evaluate(() => game.style);
    await steps(page, 1);
    const after = await page.evaluate(() => ({ style: game.style, vy: game.vy }));
    expect(after.style).toBe(before - 16);
    expect(after.vy).toBeLessThanOrEqual(9);
  });

  test('running into a beginner knocks both over (+20 for the beginner, -32 for the crash)', async ({ page }) => {
    await openGame(page);
    await setup(page, { px: 0, py: 600, vy: 16, f: 0 });
    await steps(page, 4);
    const i = await putAhead(page, { type: 'npc', vx: 0, vy: 0 }, 18);
    await steps(page, 1);
    const r = await page.evaluate(i => ({ fallen: game.entities[i].fallen, f: game.f, style: game.style }), i);
    expect(r).toEqual({ fallen: true, f: 11, style: 20 - 32 });
  });
});

test.describe('input', () => {
  test('any key starts; Space starts without hopping', async ({ page }) => {
    await openGame(page);
    await page.keyboard.press('KeyX');
    expect(await page.evaluate(() => game.state)).toBe('ski');
    await page.evaluate(() => reset());
    await page.keyboard.press('Space');
    expect(await page.evaluate(() => [game.state, game.inAir])).toEqual(['ski', 0]);
  });

  test('the keyboard is not overridden by a resting mouse', async ({ page }) => {
    await openGame(page);
    await page.evaluate(() => { reset(); game.state = 'ski'; });
    await page.mouse.move(400, 500);
    await page.keyboard.press('KeyQ');
    await page.waitForTimeout(200);
    expect(await page.evaluate(() => [game.f, mouseSteer])).toEqual([3, false]);
  });

  test('no input while paused; a click resumes', async ({ page }) => {
    await openGame(page);
    await page.evaluate(() => { reset(); game.state = 'ski'; });
    await page.keyboard.press('KeyP');
    await page.keyboard.press('Space');
    expect(await page.evaluate(() => [game.paused, game.inAir])).toEqual([true, 0]);
    await page.mouse.click(300, 300);
    expect(await page.evaluate(() => [game.paused, game.inAir])).toEqual([false, 0]);
  });

  test('M toggles sound and remembers it', async ({ page }) => {
    await openGame(page);
    const before = await page.evaluate(() => audio.muted);
    await page.keyboard.press('KeyM');
    expect(await page.evaluate(() => audio.muted)).toBe(!before);
    expect(await page.evaluate(() => localStorage.getItem('snow-chaser-muted'))).toBe(before ? '0' : '1');
    await page.keyboard.press('KeyM');
  });
});
