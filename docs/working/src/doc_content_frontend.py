"""Content of the frontend development report. Edit the text here, then run:
DOC=frontend ~/slides-venv/bin/python build_project_documentation.py OUT_DIR
"""
from doc_core import h1, h2, h3, p, ul, ol, pb, table, img, grid, refs

# ---------------------------------------------------------------- requirement checklist data
# (id, short text, priority, design status, where it is designed)
P1, P2, P3, LATER, NOFE = 'P1', 'P2', 'P3', 'Later', 'Not frontend'
C, PA, NS, NA = 'Complete', 'Partly complete', 'Not started', 'Not applicable'
FR = [
    ('FR-01', 'Sign in. Reject a request without a valid token.', P1, C, 'Login, Login: wrong password, Login: password shown, Post-login landing'),
    ('FR-02', 'One role per account. Reject a call that the role does not permit.', P1, PA, 'Student portal and staff console exist. No instructor or administrator console.'),
    ('FR-03', 'Route each task to an agent and store the route.', P1, C, '"What the assistant did" panel in the story frames'),
    ('FR-04', 'Answer a policy question only from retrieved passages, with the source.', P3, PA, 'Assistant answer (mobile), Assistant answer (tablet). No desktop chat frame for a policy answer.'),
    ('FR-05', 'Refuse and offer a person when no passage fits.', P3, NS, 'No frame'),
    ('FR-06', 'Accept English and Thai.', NOFE, NA, 'The prototype is English only by decision.'),
    ('FR-07', 'Return the own timetable, registration, fees and loans. Refuse another student.', P2, C, 'S3.1 to S3.4, Dashboard, Timetable, Grades, Fees, Library account'),
    ('FR-08', 'List free slots for an advisor appointment or a study room.', P1, C, 'S4.3, S5.2'),
    ('FR-09', 'Reserve a slot in one transaction. Reject a second reservation of the same slot.', P1, C, 'S4.4 to S4.6, S6.1 to S6.3'),
    ('FR-10', 'Cancel or reschedule only the own reservation, before the cut-off.', P1, PA, 'Booking detail, Booking detail: cancel dialog, My bookings: cancelled. No reschedule frame.'),
    ('FR-11', 'Hold a service request in one of four states.', P2, C, 'My requests, My requests: open, My requests: closed, Request detail'),
    ('FR-12', 'Tell the student on the original channel when a state changes.', P1, PA, 'Notifications, Notifications: unread, T1.4, T2.4, T2.5. No state-change message in the web chat.'),
    ('FR-13', 'Hand a chat to staff on request or on low confidence.', P1, PA, 'S1.2, S1.3, S1.4. No "ask for a person" control, no low-confidence handoff frame.'),
    ('FR-14', 'Use web, LINE and Telegram with one history per student.', LATER, C, 'LINE and Telegram frames in S1, S5, S6, T1, T2, T3, I1, I2. Real channels come after the prototype.'),
    ('FR-15', 'Ask for a yes before every write. Write an audit record.', P1, C, 'S4.4, S1.7, T2.2, T2.3'),
    ('FR-16', 'Search the library catalogue, read only.', P3, PA, 'Library, Library: journals, Library: theses, Search results'),
    ('FR-17', 'Renew a loan when the rules allow it, after a yes.', P3, C, 'Library account, Library account: loan renewed'),
    ('FR-18', 'Payment slip: the student sends it, staff check it, staff ask the assistant to record it after a yes.', P1, C, 'S1.1 to S1.8'),
    ('FR-19', 'Give each role its own tool set.', P1, PA, '"Your rights" panel in the staff chat. No instructor or administrator view.'),
    ('FR-20', 'Keep facts from a chat and load them in the next conversation.', LATER, NS, 'No frame'),
    ('FR-21', 'Send reminders and tell a watching student when a request changes.', P3, PA, 'T2.1 to T2.5, I2.1 to I2.5. No "watch a request" frame.'),
    ('FR-22', 'Keep a question when a tool fails. Retry and answer later.', P3, C, 'S9.1, S9.2'),
    ('FR-23', 'Give staff a summary and a draft reply when they take over a chat.', P2, PA, 'S1.3 shows the handoff panel. No summary text and no draft reply.'),
    ('FR-24', 'Record unanswered questions and source conflicts for an administrator.', LATER, NS, 'No frame'),
    ('FR-25', 'Upload, split, embed and index a document.', LATER, NS, 'No frame'),
    ('FR-26', 'Accept a file or photo for an open request.', P1, PA, 'S1.1 (slip photo), Apply 2 Documents. No attachment on a request.'),
    ('FR-27', 'Tell an instructor who missed a class. Send a warning after a yes.', P3, C, 'I2.1 to I2.5 (on LINE). No instructor console.'),
    ('FR-28', 'Prepare an advising brief, flag advisees, store a study plan.', LATER, NS, 'No frame'),
    ('FR-29', 'Send a bulk reminder after showing the size and a sample, and after a yes.', P1, C, 'T2.1 to T2.5, T3.1 to T3.4'),
    ('FR-30', 'Manage accounts and roles, create accounts from a file, read the audit log.', LATER, NS, 'No frame'),
    ('FR-31', 'Compute grade sums and what-if grades in code.', P3, C, 'S8.1, S8.2'),
    ('FR-32', 'Let a guest read public pages, apply and check an application.', P3, C, 'Public site, Guest pages, Apply 1 to 4, Application status'),
    ('FR-33', 'Record the route, steps and model use of every reply. Let a user rate a reply.', P2, PA, '"What the assistant did" panel. No rating control.'),
]
assert len(FR) == 33
N_P1 = sum(1 for f in FR if f[2] == P1)
N_C = sum(1 for f in FR if f[3] == C)
N_PA = sum(1 for f in FR if f[3] == PA)
N_NS = sum(1 for f in FR if f[3] == NS)
N_NA = sum(1 for f in FR if f[3] == NA)
assert N_C + N_PA + N_NS + N_NA == 33
P1_PA = sum(1 for f in FR if f[2] == P1 and f[3] == PA)
P1_C = sum(1 for f in FR if f[2] == P1 and f[3] == C)

# ================================================================ 1
h1('1. Summary and scope')
h2('1.1 Purpose of this report')
p('This report follows the course handout "Frontend Development After the SRS". The handout turns the requirements into a usable frontend in eight steps. '
  'Steps 1 to 4 plan and design the interface. Steps 5 and 6 complete the visual design and review the prototype. Steps 7 and 8 build and test the running frontend.')
p('The project is the Smart University Website, a student services assistant for the fictional Thales University. '
  'The first stage had no code. It produced a clickable Figma prototype of 270 frames in 12 stories. '
  'The next stage builds a working prototype in about three weeks. This report records the plan for that build, and it shows what the existing designs already cover.')
table('Where each handout step stands', ['Step', 'Output that the handout asks for', 'Status', 'Section'], [
    ['1', 'Prioritised frontend requirements checklist linked to the requirement IDs', 'Done', '2.1'],
    ['2', 'Screen list with the user, purpose, inputs and result of each view', 'Done', '2.2'],
    ['3', 'User-flow diagram with normal and unsuccessful paths', 'Done for the three main journeys', '2.3'],
    ['4', 'Wireframes with loading, empty, success and error states', 'Designs exist in Figma. The missing states are listed', '2.4'],
    ['5', 'Detailed interface designs ready for implementation', 'Done in Figma. Mapped to React components', '3.1'],
    ['6', 'Revised prototype, tried by someone without instructions', 'Prototype is linked. The first user test is planned', '3.2'],
    ['7', 'Running interface that supports one complete journey with sample data', 'Not started. Plan and design are in this report', '3.3'],
    ['8', 'Reviewed frontend with screenshots and a short issue checklist', 'Not started. The test plan is in this report', '3.4'],
], [8, 48, 32, 12], small=True)
h2('1.2 Decisions')
p('The team made these decisions before the build. They fix the scope, so that the three weeks go to the journeys that matter most.')
table('Decisions for the frontend build', ['No.', 'Decision', 'Reason'], [
    ['D1', 'Build a working web prototype with React, Vite, TypeScript and Tailwind CSS. The priority is the frontend.', 'The next deliverable is a working prototype that the team can demonstrate. The Figma prototype stays as the design reference.'],
    ['D2', 'Three main journeys work from start to end: S4 a student books a study room, S1 a payment slip from the student to the record, and T2 staff send a fee reminder.', 'The handout asks for one complete journey. These three show the core ideas: a booking, a person who checks, and a message that goes out after a yes.'],
    ['D3', 'All data is sample data about the fictional Thales University and the made-up student Wai Yan Lynn. Every screen that shows a generated result carries a demonstration label.', 'The handout requires that sample results are labelled as demonstrations.'],
    ['D4', 'The assistant uses a live model on the free tier of OpenRouter. A small backend service calls the model, so the key never reaches the browser. The team will not buy credits.', 'A real assistant shows the project idea better than a script. The free tier allows 20 requests a minute and 50 requests a day for one account, so the build needs a scripted fallback.'],
    ['D5', 'The backend service also holds the sample data in a small database and shares it between the student view and the staff view.', 'The slip journey starts with a student and ends with a staff member. Both must see the same data.'],
    ['D6', 'Sign-in is a mock sign-in with demo accounts for a student and a staff member.', 'Keycloak and its setup do not help the frontend journeys. They come after the prototype.'],
    ['D7', 'LINE and Telegram stay in the Figma designs. In the prototype, the student side of S1 and the delivery of T2 happen in the web app. Real channels through Chatwoot come later, if time remains.', 'A frontend prototype cannot reach the real chat apps, and the three weeks are short.'],
    ['D8', 'The staff console is built for desktop and tablet. The student views are built for desktop, tablet and mobile.', 'Staff work at a desk. Students use a phone.'],
], [6, 52, 42], small=True)
h2('1.3 What this stage does not prove')
p('Frontend checks help users correct their input. They do not establish backend security. '
  'The prototype does not prove that a booking, a payment or a message is real. It shows how the interface behaves. '
  'The live model answers from sample data only, and its answers are not measured in this stage.')

# ================================================================ 2
h1('2. Plan and design the interface')
h2('2.1 Review the frontend requirements (step 1)')
h3('Users and their tasks')
table('Users, tasks and the information each task needs', ['User', 'Main tasks in the prototype', 'Information the task needs'], [
    ['Student', 'Ask the assistant. Book a study room. See and cancel a booking. Send a payment slip. Read a reminder. See the fee balance.', 'Free rooms and times, the booking, the balance, the state of a payment, notifications.'],
    ['Staff member (Student Services)', 'Take over a chat. Check a slip and reply. Ask the assistant to record a payment. Ask who has not paid. Send a reminder after a yes.', 'The chat and the slip, the student and the open charge, the list of students who owe a fee, the draft message, the audit log.'],
    ['Guest', 'Read the public site.', 'Programs, news, fees, rules. Guests never use the assistant.'],
    ['Instructor and administrator', 'Designed on LINE only (I1, I2). No console in this stage.', 'Not needed for the three main journeys.'],
], [20, 44, 36], small=True)
h3('Existing designs')
p('The Figma file has 270 frames. The table groups them and marks each group as complete, partly complete or not started. '
  'Dark versions exist for most of the public site, the student portal and the stories, so each light frame has a twin.')
table('Existing designs in the Figma file', ['Design area', 'Frames', 'Status', 'Note'], [
    ['Public site, guest pages, login, states', '47', 'Complete', 'Home, programs, news, library, apply in four steps, application status, rules, people, login and its error.'],
    ['Student portal', '31', 'Complete', 'Dashboard, requests, bookings, booking detail with cancel dialog, profile, timetable, grades, courses, fees, library account, notifications.'],
    ['Mobile and tablet', '23', 'Partly complete', 'Home, programs, apply, dashboard, requests, assistant answer and menus. No mobile frame for bookings, fees, notifications or the chat journeys.'],
    ['Student stories (S1, S3 to S6, S8, S9)', '28', 'Complete', 'Chat on the web, LINE and Telegram, with the "What the assistant did" panel.'],
    ['Staff and instructor stories (T1 to T3, I1, I2)', '19', 'Complete', 'Staff console chat on the web, and the messages on LINE and Telegram.'],
    ['Staff console pages', '10 (inside the stories)', 'Partly complete', 'The console exists only inside the stories (conversation, assistant chat). The Queue, Requests, Bookings and Audit log pages are not designed.'],
    ['Instructor and administrator consoles', '0', 'Not started', 'Removed from the prototype by the team.'],
    ['Dark versions', '122', 'Complete', 'Twins of the light frames. Built in light mode first.'],
], [30, 9, 16, 45], small=True)
p('The three main journeys use 19 frames: S4 has 6, S1 has 8 and T2 has 5.')
h3('The requirements checklist')
p(f'The checklist links every functional requirement to the frames that design it. P1 means that a main journey needs it. P2 means that a supporting screen needs it. '
  f'P3 means that it can wait until the main journeys work. "Later" means that it comes after the prototype. {N_P1} requirements are P1. '
  f'Of all 33, {N_C} are completely designed, {N_PA} are partly designed, {N_NS} have no frame, and {N_NA} is not part of the frontend. '
  f'Of the {N_P1} P1 requirements, {P1_C} are completely designed and {P1_PA} are partly designed. The partly designed P1 requirements are the gaps that the build must close first.')
table('Frontend requirements checklist', ['ID', 'Requirement, in short', 'Priority', 'Design status', 'Where it is designed'],
      [[a, b, c, d, e] for a, b, c, d, e in FR], [8, 33, 8, 13, 38], small=True)
table('Non-functional requirements and the frontend', ['ID', 'Quality', 'What the frontend work does'], [
    ['NFR-01', 'Performance', 'Show a loading state while the assistant works. Measure the time to the first visible reply in the running prototype. The targets stay proposals.'],
    ['NFR-02', 'Security', 'Not part of the frontend stage. The mock sign-in only shows the role views. The backend checks the role on every call.'],
    ['NFR-03', 'Usability', 'Test the three journeys with new users. The target is a room booked in 90 seconds or less and in 4 messages or fewer.'],
    ['NFR-04', 'Availability', 'The prototype starts from one command. When the model is limited, the assistant says so and offers a person.'],
    ['NFR-05', 'Accuracy', 'Not part of the frontend stage. The test sets belong to the assistant work.'],
], [10, 16, 74], small=True)

h2('2.2 List the screens (step 2)')
p('The handout asks for related actions in sensible views and not for a screen for every requirement. The prototype needs 14 views. '
  'Each view has one user, one purpose, its inputs and the result that it shows. Eleven views have designs. Three need a new design in the build.')
table('Screen list', ['No.', 'View', 'User', 'Purpose', 'Inputs', 'Displayed result', 'Design'], [
    ['1', 'Sign in', 'Student, staff', 'Choose a demo account and enter the prototype.', 'Account, password', 'The home of the role. An error for a wrong password.', 'Login frames'],
    ['2', 'Student dashboard', 'Student', 'See the state of studies at a glance.', 'Buttons and links', 'Balance, open requests, next booking, grade average, loans, tables.', 'Dashboard'],
    ['3', 'Ask the assistant (student)', 'Student', 'Ask, book and send a slip by chat.', 'Text, photo, yes or no as text', 'Plain text replies and the "What the assistant did" panel.', 'S3, S4, S1.1'],
    ['4', 'My bookings', 'Student', 'See upcoming, past and cancelled bookings.', 'Tabs, a row', 'The list with the status of each booking.', 'My bookings frames'],
    ['5', 'Booking detail and cancel dialog', 'Student', 'Read one booking and cancel it.', 'Cancel button, dialog choice', 'The booking, or the state Cancelled and the slot open again.', 'Booking detail frames'],
    ['6', 'Fees', 'Student', 'See the balance and the state of a payment.', 'None', 'Balance, charge, state Paid or Open.', 'Fees, S1.8'],
    ['7', 'Notifications', 'Student', 'Read the messages that staff and the system send.', 'Mark all read', 'The unread and read messages, including the fee reminder.', 'Notifications frames'],
    ['8', 'Conversations and takeover', 'Staff', 'Take over a chat, check a slip and reply by hand.', 'Reply text, release button', 'The chat with the slip, the handoff panel and the reply.', 'S1.3, S1.4'],
    ['9', 'Ask the assistant (console)', 'Staff', 'Record a payment and send a reminder after a yes.', 'Text, yes or no as text', 'Plain text replies, the "Your rights" panel and the trace.', 'S1.6, S1.7, T1, T2, T3'],
    ['10', 'Queue', 'Staff', 'See what waits: chats and requests.', 'Row click', 'A sorted list with age and state.', 'New design'],
    ['11', 'Audit log', 'Staff', 'Check who changed what, and when.', 'Filter', 'A table of audit records, including the payment and the reminders.', 'New design'],
    ['12', 'My requests and request detail', 'Student', 'Track a request through four states.', 'Tabs, a row', 'The list, and the timeline of one request.', 'My requests frames'],
    ['13', 'Public home', 'Guest', 'Welcome and sign in.', 'Buttons', 'Home with the entry to the portal.', 'Home'],
    ['14', 'Not found and error page', 'Everyone', 'Recover from a bad address or a failure.', 'Back button', 'A clear message and a way back.', 'New design'],
], [4, 15, 9, 20, 15, 25, 12], small=True)

h2('2.3 Draw the user flows (step 3)')
p('The three main journeys follow the example in the handout: start, enter, review, confirm, result. Each diagram shows the normal path in teal and the unsuccessful paths in red. '
  'Every write asks for a yes, so each flow has a path for the answer no. Every flow also has a path for a busy assistant, because the live model can reach its limit.')
img('flow_book_room.png', 11.5, 'User flow of S4. A student books a study room. The red boxes are the unsuccessful paths.')
img('flow_payment_slip.png', 10.2, 'User flow of S1. A payment slip goes from the student to the staff member and the record.')
img('flow_fee_reminder.png', 10.2, 'User flow of T2. Staff send a fee reminder after a yes.')
p('The flows share four rules. A write never happens before a yes. The assistant never reads a payment slip, because a person decides. '
  'A failed lookup or a busy model produces a plain message and a way to try again. A screen never shows a result that the data does not hold.')

h2('2.4 Wireframes and states (step 4)')
p('The Figma file holds high-fidelity designs for every view that has a design in section 2.2. We did not draw new low-fidelity sketches for them, '
  'because the handout asks to review existing layouts before drawing new ones. We checked the layouts against the three flows instead. '
  'The handout also asks for loading, empty, success and error states. The table shows which states the designs already cover.')
STATE_ROWS = [
    ['Sign in', 'To build', 'Not needed', 'Designed', 'Designed (wrong password)'],
    ['Ask the assistant (student)', 'To build (typing indicator component exists)', 'To build (new chat with no message)', 'Designed (S4.5)', 'Partly (S9.1 tool failure exists. A busy model does not)'],
    ['My bookings', 'To build', 'To build', 'Designed', 'To build'],
    ['Fees', 'To build', 'To build (no open charge)', 'Designed (S1.8)', 'To build'],
    ['Notifications', 'To build', 'Designed (all read)', 'Designed (unread)', 'To build'],
    ['Conversations and takeover', 'To build', 'To build (no waiting chat)', 'Designed (S1.4)', 'To build'],
    ['Ask the assistant (console)', 'To build (typing indicator component exists)', 'To build', 'Designed (S1.7)', 'To build (busy model)'],
    ['Queue and audit log', 'To build', 'To build', 'New view, to build', 'To build'],
]
cells = [c for r in STATE_ROWS for c in r[1:]]
n_designed = sum(1 for c in cells if c.startswith('Designed'))
n_partly = sum(1 for c in cells if c.startswith('Partly'))
n_build = sum(1 for c in cells if c.startswith('To build') or c.startswith('New view'))
n_na = sum(1 for c in cells if c.startswith('Not needed'))
table('State coverage of the designs', ['View', 'Loading', 'Empty', 'Success', 'Error'], STATE_ROWS, [20, 20, 20, 18, 22], small=True)
p(f'The table has {len(cells)} state cells. {n_designed} are designed, {n_partly} is partly designed, {n_na} is not needed, and {n_build} still need a design. '
  'The success states are done. The loading and error states are the gap. '
  'We decide to build the missing states directly in code from the library components, such as the typing indicator, the toast and the banner, '
  'and to keep the design tokens of the Figma file. Each new state is checked on the running prototype and shown in the final report.')
p('Three views have no design: the Queue, the Audit log and the not-found page. They use the same layout parts as the designed views: the side navigation, the table rows and the cards.')

# ================================================================ 3
h1('3. Implement and check the frontend')
h2('3.1 Complete the visual design (step 5)')
p('The visual design exists as a Figma library and a prototype file. We keep it. The handout asks to preserve an established design system where one exists.')
table('Design system to keep in the build', ['Part', 'Decision'], [
    ['Colour', 'Teal is the primary colour, charcoal is the secondary and lime is the accent. Lime is only a fill with dark text, and only one lime element on a screen. Success states also carry a check icon.'],
    ['Type and spacing', 'Inter in a modular scale. An 8-point grid. The Figma variables become the Tailwind theme, so a colour or a gap has one source.'],
    ['Icons', 'Lucide, through the lucide-react package.'],
    ['Accessibility', 'The contrast of WCAG 2.2 level AA. A visible focus ring on every control. Every input has a visible label.'],
    ['Dark mode', 'Light mode is built first. Dark mode follows if time remains, because the Figma file already has the dark twins.'],
], [18, 82], small=True)
table('Figma components and their React components', ['Figma component', 'React component', 'Used in'], [
    ['Top Nav and Side Nav', 'AppShell, TopNav, SideNav', 'All signed-in views'],
    ['Button, Input, Select', 'Button, TextField, Select', 'Sign in, filters, dialogs'],
    ['Chat Bubble, Staff Message, Day Divider', 'MessageBubble, StaffMessage, DayDivider', 'Both assistant chats and the conversation view'],
    ['Typing Indicator, Chat Composer', 'TypingIndicator, Composer', 'Both assistant chats'],
    ['Agent Trace', 'AgentTrace', 'The "What the assistant did" panel'],
    ['Status Pill, Status Timeline', 'StatusPill, StatusTimeline', 'Bookings, fees, requests'],
    ['Card, Stat Card, Key Value Row', 'Card, StatCard, KeyValue', 'Dashboard, fees, detail pages'],
    ['Table row sets', 'DataTable', 'Bookings, queue, audit log'],
    ['Modal, Toast, Banner', 'Dialog, Toast, Banner', 'Cancel dialog, confirmations, the busy message'],
], [34, 36, 30], small=True)
h3('Responsive layouts')
table('Layouts by screen size', ['Size', 'Views', 'Figma coverage', 'Plan'], [
    ['Desktop, 1440 px', 'All 14 views', 'All designed views', 'Build first.'],
    ['Tablet, 768 px', 'Student views and the staff console', 'Dashboard, My requests, Assistant answer, menu', 'Responsive layout from the same components.'],
    ['Mobile, 390 px', 'Student views only', 'Home, programs, apply, dashboard, requests, assistant answer, menus', 'Responsive layout. The assistant chat uses the full screen. Bookings, fees and notifications have no mobile frame yet.'],
], [18, 24, 28, 30], small=True)
p('The staff console has no mobile layout by decision D8. Staff work at a desk, so a console on a phone adds cost and no value for this stage.')

h2('3.2 Link and review the prototype (step 6)')
p('The Figma prototype links the frames, so a user can try a complete task before the screens are coded. It has 270 frames, 4,258 links and 24 flow starting points. '
  'After every change we checked the links for breaks, the frames for a way out, and the frames for reachability from a flow start. The last check found no broken link.')
p('The handout asks someone to perform the task without instructions. We plan two tests. The first test uses the Figma prototype in the first week of the build, '
  'so that we fix confusing labels before we code them. The second test uses the running prototype in the last week. Each test has three new users and one task for each journey.')
table('Tasks for the usability tests', ['Journey', 'Task that the user gets', 'Success'], [
    ['S4', 'You need a study room for four people on Thursday afternoon. Book one, and then find your booking.', 'The room is booked in 90 seconds or less and in 4 messages or fewer. The user finds the booking in My bookings.'],
    ['S4, failure path', 'Cancel the booking that you just made.', 'The user opens the booking, reads the dialog and cancels.'],
    ['S1, student side', 'You paid your tuition. Tell the university and send the slip.', 'The user sends the slip and understands that staff will check it.'],
    ['S1, staff side', 'A student sent a slip. Check it, reply, and record the payment.', 'The record is written only after a yes, and the audit log shows it.'],
    ['T2', 'Find out who has not paid and send them a reminder.', 'The reminder is sent only after a yes, and the confirmation shows how many students got it.'],
], [14, 48, 38], small=True)
p('The observer writes down every confusing label, missing step and unclear result, and the time for each task. The final report lists the findings and the fixes.')

h2('3.3 Build the running frontend (step 7)')
h3('Architecture of the prototype')
p('The browser app talks to one small backend service. The service holds the sample data, runs the booking and payment rules, and calls the model. '
  'The browser never holds the model key. The structure follows the project architecture, with fewer parts.')
table('Parts of the prototype', ['Part', 'Choice', 'Job'], [
    ['Frontend', 'React, Vite, TypeScript, Tailwind CSS, React Router', 'The 14 views, the layouts and the chat.'],
    ['Data access', 'TanStack Query', 'Loading, error and refresh states for every list.'],
    ['Backend', 'Python and FastAPI', 'Sample-data endpoints, the rules, the assistant endpoint.'],
    ['Data', 'SQLite with seeded sample data', 'Students, rooms, slots, bookings, charges, payments, messages, audit records. One file, no setup.'],
    ['Assistant', 'OpenRouter free model behind one adapter', 'Reads the message, chooses a tool and writes the reply.'],
    ['Sign-in', 'Mock sign-in with demo accounts', 'Gives the role for the role views. No password is stored.'],
    ['Tests', 'Vitest for logic, Playwright for the journeys', 'Repeatable checks of S4, S1 and T2 in the scripted mode.'],
], [16, 40, 44], small=True)
h3('The live assistant')
ul(['One supervisor and a small set of tools: list free rooms, book a room, cancel a booking, read open charges, record a payment, list unpaid students, send reminders. The specialist agents of the full design are not needed for three journeys.',
    'The code gates every write. The model proposes a write, and the code runs it only when the next message of the user is a yes. The model cannot skip the yes.',
    'The tools take the user from the sign-in and never from the message text. A student cannot read or change another student.',
    'The assistant never reads a payment slip. A slip photo goes to staff.',
    'The model call is kept short: one call for a simple turn, so that the 50 requests a day last longer. Identical test requests come from a cache.',
    'A scripted mode answers the three journeys with fixed rules. The app uses it when the model is busy or the daily limit is reached, and it shows a label "Scripted demonstration". The same mode runs the automated tests.',
    'For the final presentation the team can record a successful run of each journey and replay it, so that a rate limit cannot stop the demonstration.'])
h3('Acceptance rules for the three journeys')
table('What done means for each journey', ['Journey', 'Done when'], [
    ['S4', 'A student asks for a room, picks one, says yes and sees the booking in My bookings. A second student who picks the same slot is told that it is gone and gets alternatives. A cancelled booking opens the slot again.'],
    ['S1', 'A student sends a slip. Staff see the chat, reply by hand, and ask the assistant to record the payment. The record is written after a yes. The student sees Paid on the Fees page and the audit log has the record.'],
    ['T2', 'Staff ask who has not paid. The assistant lists the students. After a yes, one reminder goes to each student, the student sees it in the notifications, and the audit log has the action.'],
], [10, 90], small=True)
h3('Plan for three weeks')
p('The handout allows a flexible timeline. The plan below is our order of work.')
table('Build plan', ['Week', 'Work', 'Result'], [
    ['1', 'Set up the repository, the theme from the Figma variables and the shared components. Build the shell, the mock sign-in and the student dashboard. Build the backend with sample data. Build the chat view with the scripted mode. First usability test on the Figma prototype.', 'A student and a staff member can sign in and move through the views. The scripted S4 works.'],
    ['2', 'Connect the live model and the tools. Finish S4, S1 and T2 end to end. Build the missing states: loading, empty and error. Build the queue, the audit log and the not-found page. Make the student views responsive.', 'The three journeys work with the live model and with the scripted fallback.'],
    ['3', 'Test every journey with the checklist in section 3.4. Run the second usability test. Fix the findings. Take screenshots. Record a replay of each journey. Update this report.', 'A reviewed frontend with screenshots and an issue checklist.'],
], [8, 62, 30], small=True)

h2('3.4 Test and improve the user experience (step 8)')
table('Checks for every journey', ['Check', 'How we check it'], [
    ['Navigation', 'Every menu item and link leads to a view. The back button works. No view is a dead end.'],
    ['Required fields', 'The sign-in and the filters refuse an empty entry and say why.'],
    ['Invalid entries', 'A group size such as "abc" or "0" gets a clear request to try again.'],
    ['Back and cancel', 'A cancel in the dialog changes nothing. A "no" to the assistant writes nothing.'],
    ['Empty data', 'A list with no rows shows a message and a next step.'],
    ['Error recovery', 'A busy model, a failed request and a lost connection each show a message and a way to try again. Typed text stays in the box.'],
    ['Waiting', 'Every wait longer than a moment shows a loading state.'],
    ['Responsive layout', 'Each student view works at 390, 768 and 1440 px without sideways scrolling.'],
    ['Keyboard', 'Every control can be reached and used with the keyboard.'],
    ['Focus and labels', 'The focus ring is visible. Every field has a label that a user can read.'],
    ['Contrast', 'Text and controls meet WCAG 2.2 level AA in the light theme.'],
    ['Labels for demonstration', 'Every generated result and every scripted answer is labelled as a demonstration.'],
], [22, 78], small=True)
p('After the checks, three new users repeat the tasks of section 3.2. We fix the confusing parts and record the findings. '
  'The result is a reviewed frontend with screenshots and a short issue checklist, as the handout asks.')

# ================================================================ 4
h1('4. Completion and risks')
h2('4.1 What completion means at this stage')
p('A user can move through the three main journeys, enter information, and understand the result without help from a developer. '
  'The result uses sample data and shows how the interface behaves. The frontend checks do not prove security, and they do not prove that a booking or a payment really happened.')
h2('4.2 Risks')
table('Risks of the frontend build', ['ID', 'Risk', 'What we do'], [
    ['F1', 'The free tier stops the assistant. The limit is 50 requests a day for one account, and the team will not buy credits.', 'Develop and test in the scripted mode. Use the live model only for planned checks. Keep each turn to one model call where possible. Cache repeated requests. Record a replay for the demonstration.'],
    ['F2', 'A free model calls tools badly.', 'Test two or three free models in the first week with the real tools. Keep the tool list short. The code validates every argument and gates every write.'],
    ['F3', 'Three weeks are too short for 14 views and three journeys.', 'The journeys come first. The queue, the audit log and the responsive work follow. If time runs out, we cut the dark mode, then the mobile layouts, then the queue page.'],
    ['F4', 'Loading and error states are not designed, so the build invents them.', 'Build them from the library components and the tokens, review them against the checklist, and show them in the final report.'],
    ['F5', 'The student and the staff member need the same data.', 'One backend with one database serves both views. The booking rule runs inside a transaction.'],
    ['F6', 'Too few new users take part in the usability tests.', 'Book three people for each test at the start of the week. Report the real number of users.'],
], [6, 40, 54], small=True)

# ================================================================ appendix
h1('Appendix A. Design screenshots')
p('Each picture is one frame of the Figma prototype. The frames use the made-up student Wai Yan Lynn, number 67111411.')
SH = [
    ('Dashboard: view 2 of the screen list', 'dashboard'),
    ('S4.3 Free rooms are offered: journey S4', 's4_3'),
    ('S1.3 Staff see the slip in the inbox: journey S1', 's1_3'),
    ('S1.7 The assistant writes the record after a yes: journey S1', 's1_7'),
    ('T2.3 The reminder is sent after a yes: journey T2', 't2_3'),
    ('S9.1 A tool fails and the assistant says so: an error state', 's9_1'),
]
for c, f in SH:
    img(f'shots/{f}.png', 13, c)
h1('Appendix B. Sources and links')
table('Sources used for this report', ['Item', 'Where'], [
    ['Course handout', 'Frontend Development After the SRS, a common workflow for all four student projects'],
    ['Project documentation', 'Smart University Website, Project Documentation, version 1.0 of 3 November 2026. It holds the requirements, the architecture and the diagrams.'],
    ['Feasibility report', 'Feasibility Analysis and Requirements Specification, version 3 of 17 October 2026'],
    ['Clickable prototype (Figma)', 'https://www.figma.com/design/nDM8Bg8Or66Nk5j0d2CB4m/Thales-University-Prototype?node-id=0-1&t=krdn838rmwVghV5m-1'],
    ['Project repository (GitHub)', 'https://github.com/SaiWaiYanLynn/smart-university-website'],
], [28, 72], small=True)
