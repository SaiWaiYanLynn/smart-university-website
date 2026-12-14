import { expect, test, type Browser, type Page } from '@playwright/test'

const API = 'http://127.0.0.1:8100'

test.beforeEach(async ({ request }) => {
  await request.post(`${API}/api/demo/reset`)
})

const LOGINS: Record<string, string> = {
  'Wai Yan Lynn': '67111411', John: '67111422', Siriporn: 'sarah.k', 'Sarah K.': 'sarah.k', 'Emma P.': 'emma.p',
  'David T.': 'david.t', 'Lucy L.': 'lucy.l', 'Dr. Adams': 'dr.adams', 'Dr. Stone': 'dr.stone',
}

async function signIn(page: Page, name: string) {
  await page.goto('/login')
  await page.getByLabel('Username', { exact: true }).fill(LOGINS[name] ?? name)
  await page.getByLabel('Password', { exact: true }).fill('thales')
  await page.getByRole('button', { name: 'Log in', exact: true }).click()
  await page.waitForURL((url) => !url.pathname.startsWith('/login'))
}

async function say(page: Page, text: string) {
  await page.getByRole('textbox', { name: 'Message' }).fill(text)
  await page.getByRole('button', { name: 'Send' }).click()
}

// The launcher opens the chat over the current page.
async function openAssistant(staff: Page) {
  await staff.getByRole('navigation', { name: 'Staff console' }).getByRole('link', { name: 'Ask the assistant' }).click()
  await expect(staff.getByRole('dialog', { name: 'Ask the assistant' })).toBeVisible()
}

async function newUser(browser: Browser, name: string) {
  const ctx = await browser.newContext({ baseURL: 'http://127.0.0.1:5174' })
  const page = await ctx.newPage()
  await signIn(page, name)
  return page
}

test('S4: a student books a study room and cancels it', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  await expect(page.getByRole('heading', { name: /Good morning, Wai Yan Lynn/ })).toBeVisible()
  await page.getByRole('link', { name: 'Ask assistant' }).click()
  const assistant = page.getByRole('dialog', { name: 'Ask the assistant' })
  await expect(assistant).toBeVisible()
  await expect(page).toHaveURL(/\/dashboard$/)
  await say(page, 'I need a study room for my group on Thursday afternoon')
  await expect(page.getByText('How many people? Reply with a number.')).toBeVisible()
  await say(page, '6 people')
  await expect(page.getByText('Reply with the name of the room.')).toBeVisible()
  await say(page, 'Library Room B2')
  await expect(page.getByText('Reply yes to confirm.')).toBeVisible()
  await say(page, 'yes')
  await expect(assistant.getByText(/^Booked\. Library Room B2/)).toBeVisible()
  await assistant.getByRole('button', { name: 'Close assistant' }).click()
  await expect(page).toHaveURL(/\/dashboard$/)
  await expect(page.getByRole('link', { name: 'Library Room B2', exact: true })).toBeVisible()

  await page.getByRole('link', { name: 'Ask assistant' }).click()
  await assistant.getByRole('link', { name: 'Open full assistant page' }).click()
  await expect(assistant).toBeHidden()
  await expect(page).toHaveURL(/\/assistant$/)
  await expect(page.getByText('Logged the change with your student ID')).toBeVisible()

  await page.getByRole('link', { name: 'My bookings', exact: true }).first().click()
  await expect(page.getByRole('link', { name: 'Library Room B2' })).toBeVisible()
  await page.getByRole('link', { name: 'Library Room B2' }).click()
  await page.getByRole('button', { name: 'Cancel booking' }).first().click()
  await expect(page.getByRole('dialog')).toBeVisible()
  await page.getByRole('dialog').getByRole('button', { name: 'Keep booking' }).click()
  await expect(page.getByRole('dialog')).toBeHidden()
  await page.getByRole('button', { name: 'Cancel booking' }).first().click()
  await page.getByRole('dialog').getByRole('button', { name: 'Cancel booking' }).click()
  await expect(page.getByText('Cancelled', { exact: true }).first()).toBeVisible()
})

test('S4 failure path: the slot is taken, the second student gets alternatives', async ({ page, browser }) => {
  const john = await newUser(browser, 'John')
  await signIn(page, 'Wai Yan Lynn')
  for (const p of [page, john]) {
    await p.goto('/assistant')
    await say(p, 'room for 6 people on Thursday afternoon')
    await expect(p.getByText('Reply with the name of the room.')).toBeVisible()
    await say(p, 'Library Room B2')
    await expect(p.getByText('Reply yes to confirm.')).toBeVisible()
  }
  await say(page, 'yes')
  await expect(page.getByText(/^Booked\./)).toBeVisible()
  await say(john, 'yes')
  await expect(john.getByText(/was taken a moment ago/)).toBeVisible()
})

test('S1: a payment slip goes from the student to the record', async ({ page, browser }) => {
  const staff = await newUser(browser, 'Siriporn')
  await signIn(page, 'Wai Yan Lynn')
  await page.goto('/assistant')
  await page.getByRole('button', { name: 'Attach a sample payment slip' }).click()
  await expect(page.getByAltText('The photo that you will send')).toBeVisible()
  await page.getByRole('button', { name: 'Send' }).click()
  await expect(page.getByText('A staff member from Student Services will check your slip and reply here.')).toBeVisible()
  await expect(page.getByText('While a staff member handles this conversation, the assistant is paused.')).toBeVisible()
  // The newest message stays in view after the photo has loaded.
  await expect(page.getByAltText('The photo that was sent')).toBeVisible()
  await expect(page.getByText('While a staff member handles this conversation, the assistant is paused.')).toBeInViewport()

  await staff.getByRole('link', { name: /Conversations/ }).click()
  await staff.getByText('Wai Yan Lynn').first().click()
  await expect(staff.getByRole('button', { name: 'Take over' })).toBeVisible()
  await staff.getByRole('button', { name: 'Take over' }).click()
  await expect(staff.getByText('You are handling this conversation')).toBeVisible()
  await say(staff, 'Thank you. The slip is correct.')
  await expect(page.getByText('Thank you. The slip is correct.')).toBeVisible({ timeout: 15_000 })
  await staff.getByRole('button', { name: 'Release back to assistant' }).click()

  await openAssistant(staff)
  await say(staff, "Wai Yan Lynn, ID 67111411, paid this semester's fee. Update the database.")
  await expect(staff.getByText('Reply yes to do it.')).toBeVisible()
  await say(staff, 'yes')
  await expect(staff.getByText(/A payment of 12,500 THB is recorded for Wai Yan Lynn/)).toBeVisible()
  await staff.getByRole('link', { name: 'Open full assistant page' }).click()
  await expect(staff.getByText('Logged the change with your staff ID')).toBeVisible()

  await page.getByRole('link', { name: 'Fees', exact: true }).click()
  await expect(page.getByText('Paid, ').filter({ visible: true }).last()).toBeVisible()
  await staff.getByRole('link', { name: 'Audit log' }).click()
  await expect(staff.getByText('payment.record').filter({ visible: true }).first()).toBeVisible()
})

test('T2: staff send a fee reminder after a yes', async ({ browser }) => {
  const staff = await newUser(browser, 'Siriporn')
  const john = await newUser(browser, 'John')
  await openAssistant(staff)
  await say(staff, 'How many students have not paid the tuition fee yet?')
  await expect(staff.getByText(/4 students have not paid/)).toBeVisible()
  await say(staff, 'Send them a reminder.')
  await expect(staff.getByText(/Reply yes to send to all 4 students\./)).toBeVisible()
  await say(staff, 'Yes, send it.')
  await expect(staff.getByText(/Sent\. 4 messages went out/)).toBeVisible()
  await john.goto('/notifications')
  await expect(john.getByText('Tuition fee reminder')).toBeVisible()
  await john.goto('/assistant')
  await expect(john.getByText(/Hello John\. Your tuition fee of 12,500 THB is due on 18 December/).first()).toBeVisible()
})

test('login: a wrong password shows the error and the tries left', async ({ page }) => {
  await page.goto('/login')
  await page.getByLabel('Username', { exact: true }).fill('67111411')
  await page.getByLabel('Password', { exact: true }).fill('wrong')
  await page.getByRole('button', { name: 'Log in' }).click()
  await expect(page.getByRole('alert')).toContainText('You have 2 tries left.')
  await page.getByLabel('Username', { exact: true }).fill('')
  await page.getByRole('button', { name: 'Log in' }).click()
  await expect(page.getByText('Enter your username.')).toBeVisible()
})

test('a student cannot open the staff console', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.goto('/staff/queue')
  await expect(page).toHaveURL(/\/dashboard/)
})

test('phone width: no page scrolls sideways', async ({ page, browser }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await signIn(page, 'Wai Yan Lynn')
  for (const path of ['/dashboard', '/assistant', '/bookings', '/bookings/1', '/fees', '/notifications', '/requests', '/requests/REQ-2026-0481', '/studies', '/studies?tab=grades', '/library', '/bookings/new', '/profile']) {
    await page.goto(path)
    await expect(page.getByRole('banner')).toBeVisible()
    await page.waitForTimeout(300)
    const { sw, iw } = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, iw: window.innerWidth }))
    expect(sw, `${path} is wider than the screen`).toBeLessThanOrEqual(iw)
  }
  const staff = await newUser(browser, 'Siriporn')
  await staff.setViewportSize({ width: 768, height: 1024 })
  for (const path of ['/staff/queue', '/staff/conversations', '/staff/assistant', '/staff/audit']) {
    await staff.goto(path)
    await expect(staff.getByRole('main')).toBeVisible()
    await staff.waitForTimeout(300)
    const { sw, iw } = await staff.evaluate(() => ({ sw: document.documentElement.scrollWidth, iw: window.innerWidth }))
    expect(sw, `${path} is wider than the tablet`).toBeLessThanOrEqual(iw)
  }
})

test('a demo reset sends an open page back to the login page', async ({ page, request }) => {
  await signIn(page, 'Wai Yan Lynn')
  // Wait until the dashboard has its data. A call still on the way would meet the reset and redirect before the click.
  await expect(page.getByRole('heading', { name: /Good morning/ })).toBeVisible()
  await request.post(`${API}/api/demo/reset`)
  await page.getByRole('link', { name: 'Fees', exact: true }).click()
  await expect(page).toHaveURL(/\/login/)
})

test('a message that fails to send stays in the box', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.goto('/assistant')
  await page.route('**/api/assistant/messages', (route) => route.abort())
  await say(page, 'How much do I owe?')
  await expect(page.getByText('The message was not sent', { exact: true })).toBeVisible()
  await expect(page.getByRole('textbox', { name: 'Message' })).toHaveValue('How much do I owe?')
})

test('the public home page leads to the login page and fits a phone', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')
  await expect(page.getByRole('heading', { name: /One place for everything/ })).toBeVisible()
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
  await page.getByRole('link', { name: 'Log in to your portal' }).click()
  await expect(page).toHaveURL(/\/login/)
})

test('the public site has programs, news and campus pages that fit a phone', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')
  await page.getByRole('navigation', { name: 'Public site, short' }).getByRole('link', { name: 'Programs' }).click()
  await expect(page.getByRole('heading', { level: 1, name: 'Programs' })).toBeVisible()
  await expect(page.getByRole('heading', { level: 3 })).toHaveCount(9)
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
  await page.getByRole('navigation', { name: 'Public site, short' }).getByRole('link', { name: 'News' }).click()
  await page.getByRole('link', { name: 'Final exams begin on 21 December' }).click()
  await expect(page.getByRole('heading', { level: 1, name: 'Final exams begin on 21 December' })).toBeVisible()
  await page.getByRole('link', { name: 'All news' }).click()
  await expect(page.getByRole('heading', { level: 2 })).toHaveCount(9)
  await page.getByRole('navigation', { name: 'Public site, short' }).getByRole('link', { name: 'Campus' }).click()
  await expect(page.getByRole('heading', { level: 2 })).toHaveCount(5)
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
  await expect(page.getByText('A fictional university')).toBeVisible()
})

test('requests: the tabs filter and a row opens the timeline', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.goto('/requests')
  await page.getByRole('button', { name: /^Closed/ }).click()
  await expect(page.getByRole('link', { name: 'REQ-2026-0481' })).toHaveCount(0)
  await page.getByRole('button', { name: /^Open/ }).click()
  await page.getByRole('link', { name: 'REQ-2026-0481' }).click()
  await expect(page.getByRole('heading', { name: 'Progress' })).toBeVisible()
  await expect(page.getByRole('listitem').filter({ hasText: 'Under review' }).first()).toBeVisible()
})

test('audit log: staff filter the refused calls and search', async ({ page, browser }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.goto('/assistant')
  await say(page, 'How much does student 67999999 owe?')
  await expect(page.getByText(/only read your own records/)).toBeVisible()
  const staff = await newUser(browser, 'Siriporn')
  await staff.goto('/staff/audit')
  await staff.getByRole('button', { name: /^Refused/ }).click()
  await expect(staff.getByText('blocked.read').filter({ visible: true })).toBeVisible()
  await staff.getByRole('searchbox').fill('nothing like this')
  await expect(staff.getByText('No record matches')).toBeVisible()
})

test('a rule answer links to its handbook section', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.goto('/assistant')
  await say(page, 'What documents do I need for my visa renewal?')
  await page.getByRole('link', { name: 'Read section 7.3 in the Handbook' }).click()
  await expect(page.getByRole('heading', { name: '7.3 Student visa renewal' })).toBeInViewport()
})

test('a document request goes from the student chat to staff and back', async ({ page, browser }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.goto('/assistant')
  await say(page, 'I need 2 copies of my transcript')
  await expect(page.getByText('Reply yes to submit.')).toBeVisible()
  await say(page, 'yes')
  await expect(page.getByText(/Your reference is REQ-2026-0482/)).toBeVisible()
  const staff = await newUser(browser, 'Siriporn')
  await staff.getByRole('link', { name: /REQ-2026-0482/ }).click()
  for (const action of ['Start review', 'Mark ready']) {
    await staff.getByRole('button', { name: action }).click()
    await staff.getByRole('dialog').getByRole('button', { name: 'Confirm' }).click()
    await expect(staff.getByRole('dialog')).toBeHidden()
  }
  await page.goto('/notifications')
  await expect(page.getByText('Your document is ready')).toBeVisible()
})

test('staff record a payment with the button beside the slip', async ({ page, browser }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.goto('/assistant')
  await page.getByRole('button', { name: 'Attach a sample payment slip' }).click()
  await expect(page.getByAltText('The photo that you will send')).toBeVisible()
  await page.getByRole('button', { name: 'Send' }).click()
  await expect(page.getByText('A staff member from Student Services will check your slip and reply here.')).toBeVisible()
  const staff = await newUser(browser, 'Siriporn')
  await staff.getByRole('link', { name: /Conversations/ }).click()
  await staff.getByText('Wai Yan Lynn').first().click()
  await expect(staff.getByRole('button', { name: 'Record payment' })).toBeDisabled()
  await staff.getByRole('button', { name: 'Take over' }).click()
  await staff.getByRole('button', { name: 'Record payment' }).click()
  await staff.getByRole('dialog').getByRole('button', { name: 'Confirm' }).click()
  await expect(staff.getByText(/No open charge\. Last payment: 12,500 THB on 15 December\./)).toBeVisible()
  await page.goto('/notifications')
  await expect(page.getByText('Payment recorded')).toBeVisible()
})

test('dashboard cards open the studies and library pages, and a loan is renewed', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.getByRole('link', { name: /^Grade point average/ }).click()
  await expect(page.getByRole('heading', { name: /Semester 2\/2025/ })).toBeVisible()
  await page.getByRole('button', { name: 'Timetable' }).click()
  await expect(page.getByText('ICT440 Project Studio', { exact: true }).first()).toBeVisible()
  await page.getByRole('navigation', { name: 'Main' }).getByRole('link', { name: 'Library' }).click()
  await page.getByRole('button', { name: 'Renew Clean Architecture' }).filter({ visible: true }).click()
  await page.getByRole('dialog').getByRole('button', { name: 'Confirm' }).click()
  await expect(page.getByText('Clean Architecture is now due on 1 January 2027.')).toBeVisible()
  await page.getByRole('searchbox').fill('database')
  await expect(page.getByText('Database System Concepts').filter({ visible: true })).toBeVisible()
  await expect(page.getByText('The Pragmatic Programmer')).toHaveCount(0)
})

test('the student header fits every desktop width', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  for (const width of [1024, 1280, 1440, 1536]) {
    await page.setViewportSize({ width, height: 800 })
    await page.waitForTimeout(150)
    const over = await page.evaluate(() => { const row = document.querySelector('header > div')!; return row.scrollWidth - row.clientWidth })
    expect(over, `the header is too wide at ${width}`).toBeLessThanOrEqual(0)
  }
})

test('a student books a room on the booking page', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.goto('/bookings')
  await page.getByRole('link', { name: 'New booking' }).click()
  await page.getByRole('button', { name: 'Thu 17 Dec' }).click()
  await page.getByLabel('People').selectOption('6')
  await expect(page.getByText('Too small for 6 people.')).toBeVisible()
  await page.getByRole('button', { name: /13:00 to 15:00\s*Free\s*, Library Room B2/ }).click()
  await expect(page.getByRole('dialog')).toContainText('Library Room B2, Thu 17 Dec, 13:00 to 15:00, for 6 people.')
  await page.getByRole('dialog').getByRole('button', { name: 'Confirm booking' }).click()
  await expect(page.getByRole('heading', { name: 'Library Room B2' })).toBeVisible()
  await expect(page.getByText('Booked on the booking page')).toBeVisible()
})

test('the profile page shows the account, and the code button waits for the channel gateway', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.getByRole('link', { name: /Wai Yan Lynn\s*, your profile/ }).click()
  await expect(page.getByRole('heading', { name: 'Profile' })).toBeVisible()
  await expect(page.getByText('67111411', { exact: true })).toBeVisible()
  await expect(page.getByText('The chat apps are off on this server')).toBeVisible()
  await expect(page.getByRole('button', { name: 'Get a code' })).toBeDisabled()
})

test('a notification opens its page and counts as read', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.goto('/notifications')
  await expect(page.getByText('Unread').first()).toBeAttached()
  await page.getByRole('link', { name: 'Your request is under review' }).click()
  await expect(page).toHaveURL(/\/requests\/REQ-2026-0481/)
  await page.goto('/notifications')
  await page.getByRole('button', { name: /^Unread/ }).click()
  await expect(page.getByText('All messages are read')).toBeVisible()
})

test('the assistant offers quick questions and a new chat', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.goto('/assistant')
  await expect(page.getByRole('button', { name: 'New chat' })).toBeDisabled()
  await say(page, 'How much do I owe?')
  await expect(page.getByText(/Your outstanding balance is 12,500 THB/)).toBeVisible()
  await page.getByRole('group', { name: 'Quick questions' }).getByRole('button', { name: 'What class do I have next?' }).click()
  await expect(page.getByText(/Your next class is ICT440/)).toBeVisible()
  await page.getByRole('button', { name: 'New chat' }).click()
  await page.getByRole('dialog').getByRole('button', { name: 'Keep this chat' }).click()
  await expect(page.getByText(/Your outstanding balance is 12,500 THB/)).toBeVisible()
  await page.getByRole('button', { name: 'New chat' }).click()
  await page.getByRole('dialog').getByRole('button', { name: 'Start new chat' }).click()
  await expect(page.getByText('How can I help?')).toBeVisible()
})

test('staff see an alert when a student sends a payment slip', async ({ page, browser }) => {
  const staff = await newUser(browser, 'Siriporn')
  await staff.goto('/staff/audit')
  await expect(staff.getByRole('heading', { name: 'Audit log' })).toBeVisible()
  await expect(staff.getByRole('status').filter({ hasText: 'New chat waits for staff' })).toHaveCount(0)
  await staff.waitForTimeout(6000) // one round of polling, so the first queue is known
  await signIn(page, 'Wai Yan Lynn')
  await page.goto('/assistant')
  await page.getByRole('button', { name: 'Attach a sample payment slip' }).click()
  await expect(page.getByAltText('The photo that you will send')).toBeVisible()
  await page.getByRole('button', { name: 'Send' }).click()
  const alert = staff.getByRole('status').filter({ hasText: 'New chat waits for staff' })
  await expect(alert).toBeVisible({ timeout: 15_000 })
  await alert.getByRole('link', { name: 'Open the chat' }).click()
  await expect(staff.getByRole('button', { name: 'Take over' })).toBeVisible()
})

test('admissions, calendar and contact pages fit a phone and the FAQ opens', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/admissions')
  await expect(page).toHaveTitle(/Admissions/)
  await expect(page.getByRole('heading', { level: 3 })).toHaveCount(7)
  await page.getByText('Can I apply for more than one program?').click()
  await expect(page.getByText('You can name two programs in one application')).toBeVisible()
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
  await page.goto('/calendar')
  await expect(page.getByRole('heading', { level: 2 })).toHaveCount(3)
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
  await page.goto('/contact')
  await expect(page.getByRole('heading', { level: 2 })).toHaveCount(8)
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
})

test('the library filters by field and pages the list, and the handbook search narrows the rules', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.goto('/library')
  await expect(page.getByText('Showing 12 of 40 books')).toBeVisible()
  await page.getByRole('button', { name: 'Show 12 more books' }).click()
  await expect(page.getByText('Showing 24 of 40 books')).toBeVisible()
  await page.getByRole('button', { name: /^Business/ }).click()
  await expect(page.getByText('Showing 4 of 4 books')).toBeVisible()
  await page.goto('/handbook')
  await page.getByRole('searchbox', { name: 'Search the handbook' }).fill('refund')
  await expect(page.getByRole('heading', { level: 3 })).toHaveCount(1)
  await expect(page.getByText('1 of 21 sections')).toBeVisible()
  await page.getByRole('searchbox', { name: 'Search the handbook' }).fill('zzzz')
  await expect(page.getByText('No section matches')).toBeVisible()
})

test('a page change starts at the top and the tab title names the page', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  await expect(page.getByText('Needs your attention')).toBeVisible()
  await page.goto('/library')
  await expect(page).toHaveTitle('Library | Thales University')
  await page.evaluate(() => window.scrollTo(0, 700))
  await page.getByRole('navigation', { name: 'Main' }).getByRole('link', { name: 'Fees' }).click()
  await expect(page).toHaveTitle('Fees | Thales University')
  await expect.poll(() => page.evaluate(() => window.scrollY)).toBe(0)
})

test('the staff queue shows counts and filters chats and requests', async ({ page }) => {
  await signIn(page, 'Siriporn')
  await expect(page.getByText('Chats waiting')).toBeVisible()
  await page.getByRole('button', { name: /^Chats/ }).click()
  await expect(page.getByText('Nothing waits for you')).toBeVisible()
  await page.getByRole('button', { name: /^Requests/ }).click()
  await expect(page.getByRole('link', { name: /REQ-2026-0481/ })).toBeVisible()
})

test('a confirmed booking downloads as a calendar file', async ({ page }) => {
  await signIn(page, 'Wai Yan Lynn')
  await page.getByRole('link', { name: 'Learning Commons C2', exact: true }).click()
  const [download] = await Promise.all([page.waitForEvent('download'), page.getByRole('button', { name: 'Add to calendar' }).click()])
  expect(download.suggestedFilename()).toMatch(/\.ics$/)
})

test('the Library staff see the loans, and nothing of the other units', async ({ page }) => {
  await signIn(page, 'Lucy L.')
  await expect(page).toHaveURL(/\/staff\/loans$/)
  const nav = page.getByRole('navigation', { name: 'Staff console' })
  await expect(nav.getByRole('link', { name: 'Library loans' })).toBeVisible()
  for (const hidden of [/Queue/, /Conversations/, /Unpaid fees/]) await expect(nav.getByRole('link', { name: hidden })).toHaveCount(0)
  await expect(page.getByRole('heading', { name: 'Library loans' })).toBeVisible()
  await expect(page.getByText('Overdue, 3 days').first()).toBeVisible()
  await expect(page.getByText('Introduction to Algorithms').first()).toBeVisible()
  await page.goto('/staff/conversations')
  await expect(page).toHaveURL(/\/staff\/loans$/)
  await openAssistant(page)
  await expect(page.getByText('Your unit')).toHaveCount(0)
  await say(page, 'How many students have not paid the tuition fee yet?')
  await expect(page.getByText('That is not part of the work of Library. Ask Finance or Student Services.')).toBeVisible()
  await say(page, 'Which library books are overdue or due soon?')
  await expect(page.getByText(/3 loans are due in the next 7 days or overdue, 1 overdue\./)).toBeVisible()
})

test('Finance sees the unpaid fees, and the Registrar sees only the requests', async ({ browser }) => {
  const finance = await newUser(browser, 'David T.')
  await expect(finance).toHaveURL(/\/staff\/fees$/)
  await expect(finance.getByRole('heading', { name: 'Unpaid fees' })).toBeVisible()
  await expect(finance.getByText('Students who owe').locator('..')).toContainText('4')
  const fnav = finance.getByRole('navigation', { name: 'Staff console' })
  await expect(fnav.getByRole('link', { name: /Conversations/ })).toHaveCount(0)
  await expect(fnav.getByRole('link', { name: /Library loans/ })).toHaveCount(0)
  await finance.goto('/staff/audit')
  await expect(finance.getByText('Records of the work of Finance.')).toBeVisible()

  const registrar = await newUser(browser, 'Emma P.')
  await expect(registrar).toHaveURL(/\/staff\/queue$/)
  await expect(registrar.getByText('Requests to review')).toBeVisible()
  await expect(registrar.getByText('Chats waiting')).toHaveCount(0)
  await expect(registrar.getByRole('button', { name: /^Chats/ })).toHaveCount(0)
  await expect(registrar.getByRole('link', { name: /REQ-2026-0481/ })).toBeVisible()
  await registrar.goto('/staff/fees')
  await expect(registrar).toHaveURL(/\/staff\/queue$/)
})

test('an instructor sees the classes, warns the students at risk, and the student sees it', async ({ page, browser }) => {
  await signIn(page, 'Dr. Adams')
  await expect(page).toHaveURL(/\/instructor$/)
  await expect(page.getByRole('heading', { name: 'My classes' })).toBeVisible()
  const nav = page.getByRole('navigation', { name: 'Instructor console' })
  await expect(nav.getByRole('link', { name: 'My advisees' })).toBeVisible()
  for (const hidden of [/Queue/, /Conversations/, /Audit log/, /Unpaid fees/]) await expect(nav.getByRole('link', { name: hidden })).toHaveCount(0)
  await expect(page.getByText('Today 13:00')).toBeVisible()
  await page.getByRole('link', { name: /ICT440 Project Studio/ }).click()
  await expect(page.getByRole('heading', { name: 'ICT440 Project Studio' })).toBeVisible()
  await expect(page.getByText('Below 80 percent').first()).toBeVisible()
  await expect(page.getByRole('row', { name: /John.*9 of 12.*75%/ })).toBeVisible()
  await page.getByRole('button', { name: /Send absence warning \(2\)/ }).click()
  await expect(page.getByRole('dialog', { name: 'Send the absence warning?' })).toBeVisible()
  await page.getByRole('dialog').getByRole('button', { name: 'Send 2 warnings' }).click()
  await expect(page.getByText('2 warnings sent')).toBeVisible()
  await page.goto('/instructor/classes/ICT402')
  await expect(page.getByText('You do not teach this course.')).toBeVisible()
  await page.goto('/staff/queue')
  await expect(page).toHaveURL(/\/instructor$/)

  const john = await newUser(browser, 'John')
  await john.goto('/notifications')
  await expect(john.getByText('Absence warning, ICT440')).toBeVisible()
  await john.goto('/studies')
  await expect(john.getByRole('heading', { name: 'Attendance' })).toBeVisible()
  await expect(john.getByText('9 of 12 classes, 75 percent')).toBeVisible()
  await expect(john.getByText('Below 80 percent').first()).toBeVisible()

  await page.getByRole('navigation', { name: 'Instructor console' }).getByRole('link', { name: 'Ask the assistant' }).click()
  await expect(page.getByRole('dialog', { name: 'Ask the assistant' })).toBeVisible()
  const popup = page.getByRole('dialog', { name: 'Ask the assistant' })
  await popup.getByRole('textbox', { name: 'Message' }).fill('Which students are below 80 percent attendance?')
  await popup.getByRole('button', { name: 'Send', exact: true }).click()
  await expect(page.getByText('John, 9 of 12 classes (75 percent)')).toBeVisible()
  await page.getByRole('dialog').getByRole('button', { name: 'Close assistant' }).click()
  await page.goto('/instructor/advisees')
  await expect(page.getByRole('row', { name: /Wai Yan Lynn.*GPA 3.43/ })).toBeVisible()
  await expect(page.getByText('ICT440: below 80 percent (75%)').first()).toBeVisible()
})

test('a first visit shows the tip, and hiding it sticks; the login page offers help', async ({ page }) => {
  await page.goto('/login')
  await expect(page.getByRole('link', { name: 'Contact Student Services' })).toBeVisible()
  await expect(page.getByText('Scripted demonstration')).toHaveCount(0)
  await signIn(page, 'Wai Yan Lynn')
  const tip = page.getByRole('region', { name: 'Try asking the assistant' })
  await expect(tip).toBeVisible()
  await expect(tip.getByText(/study room for my group/)).toBeVisible()
  await tip.getByRole('button', { name: 'Hide this tip' }).click()
  await expect(tip).toBeHidden()
  await page.reload()
  await expect(page.getByRole('heading', { name: /Good morning/ })).toBeVisible()
  await expect(page.getByRole('region', { name: 'Try asking the assistant' })).toHaveCount(0)
  await page.getByRole('link', { name: 'Ask assistant' }).click()
  await say(page, 'Help')
  await expect(page.getByText('Here is what I can do for you:')).toBeVisible()
  await expect(page.getByText('Scripted demonstration')).toHaveCount(0)
})
