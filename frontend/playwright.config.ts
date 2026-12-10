import { defineConfig, devices } from '@playwright/test'

// End-to-end tests. Run with: npm run test:e2e
// The dev server is started for you, or reused if one is already running.
export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? 'github' : 'list',
  use: {
    baseURL: 'http://localhost:3000',
    trace: 'retain-on-failure',
  },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'] } },
    { name: 'mobile', use: { ...devices['Pixel 7'] } },
  ],
  webServer: {
    command: 'npm run dev',
    url: 'http://localhost:3000/login',
    reuseExistingServer: !process.env.CI,
    timeout: 120_000,
    // Clearly fake Firebase values so the Google button renders. No real
    // Firebase project is contacted unless the popup is opened, which the
    // tests never do. These override any values in .env.local.
    env: {
      NEXT_PUBLIC_FIREBASE_API_KEY: 'e2e-fake-api-key',
      NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN: 'e2e-fake.firebaseapp.com',
      NEXT_PUBLIC_FIREBASE_PROJECT_ID: 'e2e-fake-project',
      NEXT_PUBLIC_FIREBASE_APP_ID: '1:000000000000:web:e2efake',
    },
  },
})
