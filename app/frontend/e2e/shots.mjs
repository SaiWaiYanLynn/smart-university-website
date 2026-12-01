// Takes screenshots of the running prototype for visual checks. Usage: node e2e/shots.mjs OUT_DIR [width]
import { chromium } from '@playwright/test'
const out = process.argv[2]
const width = Number(process.argv[3] ?? 1440)
const browser = await chromium.launch({ channel: 'chrome' })
const page = await browser.newPage({ viewport: { width, height: 900 } })
await page.goto('http://127.0.0.1:5173/login')
await page.screenshot({ path: `${out}/login-${width}.png` })
await page.getByLabel('Username').fill('67111411')
await page.getByLabel('Password', { exact: true }).fill('bad')
await page.getByRole('button', { name: 'Log in' }).click()
await page.getByRole('alert').first().waitFor()
await page.screenshot({ path: `${out}/login-error-${width}.png` })
await page.getByRole('button', { name: /Wai Yan Lynn/ }).click()
await page.waitForURL('**/dashboard')
await page.getByText('Upcoming bookings').waitFor()
await page.screenshot({ path: `${out}/dashboard-${width}.png`, fullPage: true })
for (const [path, name, wait] of [['/bookings', 'bookings', 'Learning Commons C2'], ['/fees', 'fees', 'Bank transfer details'], ['/notifications', 'notifications', 'Your request is under review']]) {
  await page.goto(`http://127.0.0.1:5173${path}`)
  await page.getByText(wait).first().waitFor()
  await page.screenshot({ path: `${out}/${name}-${width}.png`, fullPage: true })
}
await page.goto('http://127.0.0.1:5173/bookings/1')
await page.getByRole('button', { name: 'Cancel booking' }).first().click()
await page.getByRole('dialog').waitFor()
await page.screenshot({ path: `${out}/cancel-${width}.png` })
await browser.close()
