import { defineConfig } from '@playwright/test'

export default defineConfig({
  workers: 1,
  use: { baseURL: 'http://localhost:5173', channel: process.platform === 'win32' ? 'chrome' : undefined },
  webServer: { command: 'npm run dev -- --strictPort', url: 'http://localhost:5173', reuseExistingServer: true }
})
