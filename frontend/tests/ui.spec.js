import { test, expect } from '@playwright/test'

test('signed out redirects and password validation', async ({ page }) => {
  await page.route('**/api/v1/profile', route => route.fulfill({ status: 401, json: {} }))
  await page.goto('/dashboard')
  await expect(page).toHaveURL(/login$/)
  await page.getByText('Create an account').click()
  await page.getByLabel('Full name').fill('Sample Student')
  await page.getByLabel('Email').fill('student@example.org')
  await page.locator('[name=password]').fill('ExamplePass123')
  await page.locator('[name=confirm]').fill('DifferentPass123')
  await page.getByRole('button', { name: 'Create account' }).click()
  await expect(page.getByRole('alert')).toContainText('must match')
})

for (const width of [320, 768, 1024, 1440]) {
  test('synthetic workspace at ' + width, async ({ page }) => {
    await page.setViewportSize({ width, height: 860 })
    const fixtures = {
      profile: { name: 'Test Student', email: 'test@example.org' },
      analyses: { rows: [{ id: 1, title: 'Developer', score: 70, date: '2026-01-01' }], resumes: [] },
      'resumes/1': { skills: ['Python'], info: {}, filename: 'sample.pdf' },
      'analyses/1': { title: 'Developer', scores: { Skills: 100 }, groups: {}, recommendations: [] }
    }
    await page.route('**/api/v1/**', route => route.fulfill({ json: fixtures[route.request().url().split('/v1/')[1]] }))
    for (const path of ['', 'dashboard','upload','job/1','results/1','recommendations/1','history','profile','missing']) {
      await page.goto('/' + path)
      await expect(page.locator('h1')).toBeVisible()
      await expect(page.getByRole('alert')).toHaveCount(0)
      expect(await page.evaluate(() => document.documentElement.scrollWidth), path).toBe(width)
      if (path === 'upload') {
        await page.locator('input[type=file]').setInputFiles({name:'bad.txt', mimeType:'text/plain', buffer:Buffer.from('synthetic')})
        await expect(page.getByRole('alert')).toBeVisible()
      }
    }
  })
}
