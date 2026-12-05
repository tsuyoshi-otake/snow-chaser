// Property-based tests (fast-check) for the pure parts of the simulation.
// Each generated case is evaluated inside the page against the real code.
import { test, expect } from '@playwright/test';
import fc from 'fast-check';
import { openGame } from './helpers.mjs';

const RUNS = Number(process.env.PBT_RUNS || 150);

test.describe('properties', () => {
  test.beforeEach(async ({ page }) => { await openGame(page); });

  test('velStep moves vy toward the frame target without overshooting', async ({ page }) => {
    await fc.assert(fc.asyncProperty(
      fc.integer({ min: 0, max: 21 }).filter(f => f !== 11 && f !== 12),
      fc.integer({ min: -40, max: 40 }), fc.integer({ min: -10, max: 40 }),
      async (f, vx, vy) => {
        const r = await page.evaluate(([f, vx, vy]) => {
          game.f = f; game.vx = vx; game.vy = vy;
          velStep();
          return { vx: game.vx, vy: game.vy, target: VEL[f][1],
                   cap: VEL[f][3] * Math.max(0, vy) / 2, xrel: XREL[f] };
        }, [f, vx, vy]);
        const lo = Math.min(vy, r.target), hi = Math.max(vy, r.target);
        expect(r.vy).toBeGreaterThanOrEqual(lo);
        expect(r.vy).toBeLessThanOrEqual(hi);
        expect(Math.abs(r.vy - vy)).toBeLessThanOrEqual(2);
        // horizontal: the speed along the frame's direction moves toward the cap
        const xr = r.xrel || Math.sign(vx);
        const a0 = xr * vx, a1 = xr * r.vx;
        if (a0 <= r.cap) { expect(a1).toBeGreaterThanOrEqual(a0); expect(a1).toBeLessThanOrEqual(r.cap + 1e-9); }
        else { expect(a1).toBeLessThanOrEqual(a0); expect(a1).toBeGreaterThanOrEqual(r.cap - 1e-9); }
        expect(Math.abs(r.vx)).toBeLessThanOrEqual(Math.max(Math.abs(vx), r.cap) + 1e-9);
      }), { numRuns: RUNS });
  });

  test('a crash bleeds both velocities toward zero, then the skier sits', async ({ page }) => {
    await fc.assert(fc.asyncProperty(
      fc.integer({ min: -30, max: 30 }), fc.integer({ min: -30, max: 30 }),
      async (vx, vy) => {
        const r = await page.evaluate(([vx, vy]) => {
          game.f = 11; game.vx = vx; game.vy = vy;
          let n = 0;
          while (game.f === 11 && n < 100) { velStep(); n++; }
          return { f: game.f, vx: game.vx, vy: game.vy, n };
        }, [vx, vy]);
        expect(r).toMatchObject({ f: 12, vx: 0, vy: 0 });
        expect(r.n).toBe(Math.max(1, Math.abs(vx), Math.abs(vy)));
      }), { numRuns: RUNS });
  });

  test('mouse steering picks a valid frame and is mirror-symmetric', async ({ page }) => {
    const mirror = { 0: 0, 1: 4, 2: 5, 3: 6, 4: 1, 5: 2, 6: 3 };
    await fc.assert(fc.asyncProperty(
      fc.integer({ min: -2000, max: 2000 }).filter(x => x !== 0), fc.integer({ min: -2000, max: 2000 }),
      async (dx, dy) => {
        const [g, gm, a] = await page.evaluate(([dx, dy]) =>
          [groundFrameFromMouse(dx, dy), groundFrameFromMouse(-dx, dy), airFrameFromMouse(dx, dy)], [dx, dy]);
        expect(g).toBeGreaterThanOrEqual(0); expect(g).toBeLessThanOrEqual(6);
        expect(a).toBeGreaterThanOrEqual(13); expect(a).toBeLessThanOrEqual(16);
        expect(gm).toBe(mirror[g]);
      }), { numRuns: RUNS });
  });

  test('a gate passed entirely on one side is judged by that side alone', async ({ page }) => {
    await fc.assert(fc.asyncProperty(
      fc.constantFrom('flagR', 'flagB'), fc.boolean(),
      fc.integer({ min: 1, max: 200 }), fc.integer({ min: 1, max: 200 }),
      fc.integer({ min: 1, max: 24 }), fc.integer({ min: 0, max: 23 }),
      async (type, leftSide, off0, off1, vy, before) => {
        const flagX = -448;
        const sign = leftSide ? -1 : 1;
        const r = await page.evaluate(([type, flagX, x0, x1, vy, before]) => {
          reset(); game.state = 'ski'; game.course = 'ss';
          const g = { type, x: flagX, gateY: 5000, gate: 999 };
          game.nextGate = g;
          const prevY = 5000 - before, prevX = x0;
          game.px = x1; game.py = prevY + vy;
          if (game.py <= 5000) game.py = 5000 + 1;   // make sure the gate line is crossed
          gateCheck('ss', prevX, prevY);
          return { passed: !!g.passed, missed: !!g.missed };
        }, [type, flagX, flagX + sign * off0, flagX + sign * off1, vy, before]);
        // red: left side is correct; blue: right side is correct
        const ok = type === 'flagR' ? leftSide : !leftSide;
        expect(r).toEqual({ passed: ok, missed: !ok });
      }), { numRuns: RUNS });
  });

  test('high-score lists stay sorted, capped at 10 and keep the best run', async ({ page }) => {
    await fc.assert(fc.asyncProperty(
      fc.constantFrom('ss', 'gs', 'fs'),
      fc.array(fc.integer({ min: -500, max: 5000 }), { minLength: 1, maxLength: 25 }),
      async (course, values) => {
        const list = await page.evaluate(([course, values]) => {
          game.scores = { ss: [], fs: [], gs: [] };
          for (const v of values) {
            reset(); game.state = 'ski'; game.course = course;
            if (course === 'fs') { game.courseStyle0 = 0; game.style = v; }
            else { game.elapsed = 100000; game.courseT0 = game.elapsed - Math.abs(v) / 10; }
            endCourse('x', 0);
          }
          return game.scores[course].map(e => e.v);
        }, [course, values]);
        const better = course === 'fs' ? (a, b) => b - a : (a, b) => a - b;
        expect(list.length).toBe(Math.min(10, values.length));
        expect(list).toEqual([...list].sort(better));
        const all = values.map(v => course === 'fs' ? v : Math.round(Math.abs(v) / 10 * 100) / 100);
        expect(list[0]).toBeCloseTo([...all].sort(better)[0], 6);
      }), { numRuns: 60 });
  });
});
