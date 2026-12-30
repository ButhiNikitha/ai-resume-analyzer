import { defineConfig } from '@playwright/test'

const integrated = process.env.INTEGRATED_UI
const baseURL = integrated ? "http://localhost:5050" : "http://localhost:5173"

export default defineConfig({
  workers: 1,
  timeout: 120000,
  expect: { timeout: 10000 },
  use: { baseURL, channel: process.platform === 'win32' ? 'chrome' : undefined },
  webServer: integrated ? {
    command: 'python -m waitress --listen=127.0.0.1:5050 run:app',
    cwd: '../backend',
    env: { FRONTEND_URL: baseURL },
    url: baseURL + '/api/v1/health'
  } : { command: 'npm run dev -- --strictPort', url: 'http://localhost:5173', reuseExistingServer: true }
})
