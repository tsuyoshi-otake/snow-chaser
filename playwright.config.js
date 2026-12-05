import { defineConfig, devices } from '@playwright/test';

const PORT = Number(process.env.PORT || 4173);
// served under /snow-chaser/ like GitHub Pages, so broken absolute paths would show up
const BASE = `http://127.0.0.1:${PORT}/snow-chaser/`;
const desktop = { testIgnore: /touch\.spec/ };
const mobile = { testMatch: /touch\.spec/ };

export default defineConfig({
  testDir: 'tests',
  timeout: 90_000,
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  reporter: process.env.CI ? [['github'], ['list']] : 'list',
  use: { baseURL: BASE },
  webServer: {
    command: `node tests/server.mjs ${PORT}`,
    url: BASE,
    reuseExistingServer: !process.env.CI,
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] }, ...desktop },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] }, ...desktop },
    { name: 'webkit', use: { ...devices['Desktop Safari'] }, ...desktop },
    { name: 'mobile-chrome', use: { ...devices['Pixel 7'] }, ...mobile },
    { name: 'mobile-safari', use: { ...devices['iPhone 13'] }, ...mobile },
  ],
});
