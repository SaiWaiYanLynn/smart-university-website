// Screenshots of the student pages and the staff console at phone and tablet width. Usage: node e2e/shots-responsive.mjs OUT_DIR
import { chromium } from '@playwright/test'
const out = process.argv[2]
const base = 'http://127.0.0.1:5173'
await fetch('http://127.0.0.1:8000/api/demo/reset', { method: 'POST' })
const browser = await chromium.launch({ channel: 'chrome' })
const wide = async (p, label) => { const r = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, iw: window.innerWidth })); if (r.sw > r.iw) console.log('OVERFLOW', label, r.sw, '>', r.iw) }
for (const [w, h] of [[390, 844], [768, 1024]]) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h } })
  const p = await ctx.newPage()
  await p.goto(base + '/login'); await p.getByRole('heading', { name: 'Log in to your portal' }).waitFor(); await p.waitForTimeout(400); await p.screenshot({ path: `${out}/${w}-login.png`, fullPage: true })
  await p.getByRole('button', { name: /Wai Yan Lynn/ }).click(); await p.waitForURL('**/dashboard'); await p.getByText('Upcoming bookings').waitFor()
  for (const [path, name, wait] of [['/dashboard', 'dashboard', 'Upcoming bookings'], ['/bookings', 'bookings', 'Learning Commons C2'], ['/fees', 'fees', 'Bank transfer details'], ['/notifications', 'notifications', 'Your request is under review'], ['/requests', 'requests', 'REQ-2026-0481']]) {
    await p.goto(base + path); await p.getByText(wait).filter({ visible: true }).first().waitFor(); await wide(p, `${w} ${name}`); await p.screenshot({ path: `${out}/${w}-${name}.png`, fullPage: true })
  }
  await p.evaluate(() => fetch('/api/assistant/reset', { method: 'POST', headers: { Authorization: 'Bearer ' + localStorage.getItem('thales_token') } }))
  await p.goto(base + '/assistant'); await p.getByText('How can I help?').waitFor(); await p.screenshot({ path: `${out}/${w}-assistant-empty.png`, fullPage: true })
  await p.getByRole('textbox', { name: 'Message' }).fill('room for 6 people on Thursday afternoon'); await p.getByRole('button', { name: 'Send' }).click(); await p.getByText('Reply with the name of the room.').waitFor(); await wide(p, `${w} assistant-chat`)
  await p.screenshot({ path: `${out}/${w}-assistant-chat.png`, fullPage: true })
  await p.goto(base + '/bookings/1'); await p.getByText('Booking details').waitFor(); await wide(p, `${w} booking-detail`); await p.screenshot({ path: `${out}/${w}-booking-detail.png`, fullPage: true })
  await p.getByRole('button', { name: /Open the menu/ }).click().catch(() => {}); await p.screenshot({ path: `${out}/${w}-menu.png` })
  const s = await ctx.newPage(); await s.goto(base + '/login'); await s.evaluate(() => localStorage.clear()); await s.reload(); await s.getByRole('heading', { name: 'Log in to your portal' }).waitFor()
  await s.getByLabel('Username', { exact: true }).fill('sarah.k'); await s.getByLabel('Password', { exact: true }).fill('thales'); await s.getByRole('button', { name: 'Log in', exact: true }).click(); await s.waitForURL('**/staff/queue'); await s.getByText('Chats and requests that wait').waitFor(); await wide(s, `${w} staff-queue`)
  await s.screenshot({ path: `${out}/${w}-staff-queue.png`, fullPage: true })
  await s.goto(base + '/staff/audit'); await s.getByText('Every change, every personal read').waitFor(); await wide(s, `${w} staff-audit`); await s.screenshot({ path: `${out}/${w}-staff-audit.png`, fullPage: true })
  await ctx.close()
}
await browser.close()
