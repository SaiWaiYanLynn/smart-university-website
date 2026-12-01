import { defineConfig } from '@playwright/test'

// The tests start their own servers on other ports, with a fresh database and the scripted assistant, so they never touch your demo data.
export default defineConfig({
  testDir: 'e2e',
  testMatch: '*.spec.ts',
  workers: 1,
  timeout: 60_000,
  expect: { timeout: 10_000 },
  use: { baseURL: 'http://127.0.0.1:5174', channel: 'chrome', trace: 'retain-on-failure' },
  webServer: [
    {
      command: 'uv run uvicorn thales.main:app --port 8100',
      cwd: '../backend',
      url: 'http://127.0.0.1:8100/api/health',
      env: { THALES_DB_PATH: '/tmp/thales-e2e.db', THALES_UPLOAD_DIR: '/tmp/thales-e2e-uploads', THALES_ASSISTANT_MODE: 'scripted', THALES_DEMO_FROZEN: 'true', THALES_OPENROUTER_API_KEY: '' },
      reuseExistingServer: false,
    },
    { command: 'npx vite --port 5174 --strictPort --host 127.0.0.1', url: 'http://127.0.0.1:5174', env: { API_TARGET: 'http://127.0.0.1:8100' }, reuseExistingServer: false },
  ],
})
