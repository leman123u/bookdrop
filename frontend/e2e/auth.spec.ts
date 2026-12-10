import { expect, test } from '@playwright/test'

// These tests need only the frontend. They do not call the backend.

test('login page shows the sign-in form', async ({ page }) => {
  await page.goto('/login')
  await expect(page.getByText('Sign in to your account')).toBeVisible()
  await expect(page.getByPlaceholder('Email address')).toBeVisible()
  await expect(page.getByPlaceholder('Password')).toBeVisible()
})

test('submitting an empty login form shows field errors', async ({ page }) => {
  await page.goto('/login')
  await page.getByPlaceholder('Password').press('Enter')
  await expect(page.getByText('Enter a valid email')).toBeVisible()
  await expect(page.getByText('Password is required')).toBeVisible()
})

for (const path of ['/shelves', '/discover']) {
  test(`${path} sends a signed-out visitor to login`, async ({ page }) => {
    await page.goto(path)
    await expect(page).toHaveURL(/\/login$/)
  })
}

test('register page is reachable from login', async ({ page }) => {
  await page.goto('/register')
  await expect(page.getByPlaceholder('Email address')).toBeVisible()
})

// The webServer in playwright.config.ts sets fake NEXT_PUBLIC_FIREBASE_* values,
// so the Google button renders. The Google popup itself is not automated.
for (const path of ['/login', '/register']) {
  test(`${path} offers Continue with Google above the form`, async ({ page }) => {
    await page.goto(path)
    const button = page.getByRole('button', { name: 'Continue with Google' })
    await expect(button).toBeVisible()
    await expect(button).toBeEnabled()
    await expect(page.getByText('or', { exact: true })).toBeVisible()

    // The button comes before the email field in the page.
    const buttonBox = await button.boundingBox()
    const emailBox = await page.getByPlaceholder('Email address').boundingBox()
    if (!buttonBox || !emailBox) throw new Error('Expected both elements to have a layout box')
    expect(buttonBox.y).toBeLessThan(emailBox.y)
  })
}

test('Google button is reachable by keyboard', async ({ page }) => {
  await page.goto('/login')
  const button = page.getByRole('button', { name: 'Continue with Google' })
  await button.focus()
  await expect(button).toBeFocused()
})
