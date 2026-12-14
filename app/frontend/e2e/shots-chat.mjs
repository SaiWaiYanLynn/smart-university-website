// Screenshots of the chat screens on the demo servers. Usage: node e2e/shots-chat.mjs OUT_DIR
import { chromium } from '@playwright/test'
const out = process.argv[2]
const base = 'http://127.0.0.1:5173'
await fetch('http://127.0.0.1:8000/api/demo/reset', { method: 'POST' })
const browser = await chromium.launch({ channel: 'chrome' })
const mk = async (name, w = 1440, h = 900) => { const c = await browser.newContext({ viewport: { width: w, height: h } }); const p = await c.newPage(); await p.goto(base + '/login'); await p.getByLabel('Username', { exact: true }).fill({ 'Wai Yan Lynn': '67111411', Siriporn: 'sarah.k' }[name]); await p.getByLabel('Password', { exact: true }).fill('thales'); await p.getByRole('button', { name: 'Log in', exact: true }).click(); await p.waitForURL((u) => !u.pathname.startsWith('/login')); return p }
const say = async (p, t) => { await p.getByRole('textbox', { name: 'Message' }).fill(t); await p.getByRole('button', { name: 'Send' }).click() }
const wyl = await mk('Wai Yan Lynn'); const staff = await mk('Siriporn')
await wyl.getByRole('link', { name: 'Ask assistant' }).click(); await wyl.getByText('How can I help?').waitFor()
await wyl.screenshot({ path: `${out}/chat-empty.png` })
await say(wyl, 'I need a study room for my group on Thursday afternoon'); await wyl.getByText('How many people?').first().waitFor()
await say(wyl, '6 people'); await wyl.getByText('Reply with the name of the room.').waitFor()
await say(wyl, 'Library Room B2'); await wyl.getByText('Reply yes to confirm.').waitFor()
await wyl.screenshot({ path: `${out}/chat-s4-confirm.png` })
await say(wyl, 'yes'); await wyl.getByText(/^Booked\./).waitFor()
await wyl.screenshot({ path: `${out}/chat-s4-booked.png` })
await wyl.getByRole('button', { name: 'Attach a sample payment slip' }).click(); await wyl.getByRole('button', { name: 'Send' }).click()
await wyl.getByText('will check your slip').waitFor()
await wyl.screenshot({ path: `${out}/chat-slip.png` })
await staff.getByRole('link', { name: /Conversations/ }).click(); await staff.getByText('Wai Yan Lynn').first().waitFor()
await staff.screenshot({ path: `${out}/staff-conversations.png` })
await staff.getByText('Wai Yan Lynn').first().click(); await staff.getByRole('button', { name: 'Take over' }).click(); await staff.getByText('You are handling this conversation').waitFor()
await say(staff, 'Thank you. The slip is correct. I check it now.')
await staff.waitForTimeout(600)
await staff.screenshot({ path: `${out}/staff-takeover.png` })
await staff.getByRole('button', { name: 'Release back to assistant' }).click()
await staff.getByRole('navigation', { name: 'Staff console' }).getByRole('link', { name: 'Ask the assistant' }).click(); await staff.getByRole('heading', { name: 'Ask the assistant' }).waitFor()
await say(staff, "Wai Yan Lynn, ID 67111411, paid this semester's fee. Update the database."); await staff.getByText('Reply yes to do it.').waitFor()
await say(staff, 'yes'); await staff.getByText(/is recorded for Wai Yan Lynn/).waitFor()
await staff.screenshot({ path: `${out}/staff-assistant.png` })
const m = await mk('Wai Yan Lynn', 390, 844); await m.getByRole('link', { name: 'Ask assistant' }).or(m.getByRole('button', { name: /Open the menu/ })).first().waitFor()
await m.goto(base + '/assistant'); await m.getByText('Thales Assistant').waitFor(); await m.screenshot({ path: `${out}/chat-mobile.png`, fullPage: true })
await browser.close()
