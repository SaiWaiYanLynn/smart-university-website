"""Deck FE, the frontend, UX and UI of the Smart University Website. Built from real screenshots of the running app (img/fe). Theme A."""
import lib
from lib import C
import kit

SECTIONS = ['Users', 'Agent', 'Foundations', 'Laws', 'Access', 'Screens', 'Build', 'Quality']


def N(say, show='', prove='', mins=1):
    out = f'TIME: {mins} min. SAY: {say}'
    if show:
        out += f' SHOW: {show}'
    if prove:
        out += f' PROVE: {prove}'
    return out


def new(d, title, over, sec, notes=''):
    s = d.add(notes=notes, section=sec)
    y = kit.hdr(s, title, over, size=50)
    return s, y


def shot_slide(d, sec, title, over, img, callouts, caption, notes='', imgw=1120, cw=640):
    s, y = new(d, title, over, sec, notes)
    s.device(img, 96, y, imgw, caption)
    x = 96 + imgw + 44
    yy = y + 6
    for i, (t, b) in enumerate(callouts, 1):
        yy = s.callout(x, yy, 1824 - x, i, t, b, size=24) + 30
    return s


def law_slide(d, title, over, law, formula, applied, result, notes='', evidence=None):
    s, y = new(d, title, over, 'Laws', notes)
    # left: the idea
    s.rect(96, y, 780, 560, fill=C['teal_tint'], stroke=C['teal_200'], r=18)
    s.text(128, y + 26, 716, 'THE IDEA', size=22, weight=700, color=C['teal'], tracking=2)
    yy = s.text(128, y + 66, 716, law, size=30, weight=600, color=C['ink'], lh=1.3)
    if formula:
        yy += 26
        s.rect(128, yy, 716, 120, fill=C['bg'], stroke=C['teal_200'], r=12)
        s.text(148, yy + 16, 676, formula[0], size=30, weight=700, color=C['teal_dark'], align='c', lh=1.2)
        s.text(148, yy + 62, 676, formula[1], size=22, color=C['muted'], align='c', lh=1.25)
    # right: how we used it
    s.text(930, y, 894, 'WHERE WE USED IT', size=22, weight=700, color=C['teal'], tracking=2)
    s.bullets(930, y + 44, 894, applied, size=26, gap=18)
    kit.note_bar(s, y + 590, result, size=26)
    return s


def make():
    d = lib.Deck('Deck_Frontend_UX_UI', 'Smart University Website: Frontend, UX and UI', theme='A', sections=SECTIONS)

    # ------------------------------------------------------------------ 1 title
    s = d.add(kind='dark', bg='#0B3D39', footer=False, number=False, notes=N(
        'Today we show the main feature, an assistant that acts and not only answers, and how the website around it looks and why, and which design theory sits behind each choice. Every number in this deck comes from the running app or from a test we ran.', mins=1))
    s.rect(96, 150, 160, 14, fill=C['lime'])
    s.text(96, 196, 1500, 'Designing the Smart\nUniversity Website', size=104, weight=700, color='#FFFFFF', lh=1.02)
    s.text(96, 460, 1300, 'The assistant that acts, and the frontend, UX and UI around it: the theory we used, the rules in the code and the screens that came out.', size=38, color='#CFE8E4', lh=1.3)
    s.pill(96, 700, 'React 19', fill='#115E59', color='#CCFBF1', size=26, h=48)
    s.pill(250, 700, 'TypeScript', fill='#115E59', color='#CCFBF1', size=26, h=48)
    s.pill(432, 700, 'Tailwind v4', fill='#115E59', color='#CCFBF1', size=26, h=48)
    s.pill(646, 700, 'WCAG 2.2 AA', fill='#115E59', color='#CCFBF1', size=26, h=48)
    s.pill(886, 700, 'Light and dark', fill='#115E59', color='#CCFBF1', size=26, h=48)
    s.text(96, 830, 1500, 'IT Project I  ·  Final presentation  ·  15 December 2026', size=32, weight=600, color='#99F6E4')
    s.text(96, 884, 1700, 'Group S  ·  Krirk University  ·  Instructor: Dr. Aftab Alam Janisar', size=28, color='#CFE8E4')
    s.text(96, 936, 1700, 'Wai Yan Lynn  ·  Pyae Sone  ·  Nang Ying Noom Lao  ·  Myat Hsu Hnin', size=28, color='#CFE8E4')
    s.text(96, 988, 1700, 'Thales University is fictional. All data in the screenshots is sample data.', size=22, color='#8FBFB8')

    # ------------------------------------------------------------------ 2 agenda
    s, y = new(d, 'Eight parts, from the user to the evidence', 'Agenda', 'Users', N(
        'Eight parts. We start with who the interface is for, then the main feature, the agent that acts, then the visual foundations, then the theory, then accessibility, then every screen, then how it is built, then the proof.', mins=1))
    rows = [
        ('1', 'Users and goals', 'Who it is for and what the research asked of the interface', '3 slides'),
        ('2', 'The main feature: the assistant that acts', 'Answers with sources, reads records, changes them after a yes', '15 slides'),
        ('3', 'Visual foundations', 'Tokens, colour, contrast, type, spacing, dark mode', '7 slides'),
        ('4', 'Laws and theories', 'Fitts, Hick, Miller, Gestalt, Doherty and more, with proof', '11 slides'),
        ('5', 'Accessibility', 'WCAG 2.2 AA, and what the scanner found', '3 slides'),
        ('6', 'Screens and features', 'The public site, the portal and the staff console', '13 slides'),
        ('7', 'How it is built', 'Responsive design, speed, architecture and components', '5 slides'),
        ('8', 'Quality and next steps', 'Tests, what we fixed this week, usability plan, limits', '7 slides'),
    ]
    yy = y - 6
    for n, t, b, c in rows:
        s.ellipse(96, yy + 4, 52, 52, fill=C['teal'])
        s.text(96, yy + 13, 52, n, size=28, weight=700, color=C['white'], align='c', lh=1.1)
        s.text(184, yy, 1100, t, size=30, weight=700, color=C['ink'], lh=1.2)
        s.text(184, yy + 38, 1200, b, size=22, color=C['muted'], lh=1.25)
        s.text(1560, yy + 8, 264, c, size=26, weight=600, color=C['teal'], align='r', lh=1.2)
        yy += 96

    # ------------------------------------------------------------------ 3 users
    s, y = new(d, 'Four kinds of user, all built, one persona', 'Users', 'Users', N(
        'Design starts with the user. We have four kinds of user and all four are built. Guests read the public site. Students use the portal and the assistant. Staff work in one of four units, and each unit sees only its own work. Instructors see their classes and advisees. The administrator view is planned for Project II, and we say so openly.', prove='CLAUDE.md sections 4 and 6, the 17-site survey.', mins=1.5))
    cols = [
        ('Guest', 'Reads the public site and applies. Never uses the assistant.', 'Home, Programs, Admissions, News, Campus, Contact, Calendar', 'Built', C['green']),
        ('Student', 'Does things by conversation or by pages: fees, requests, rooms, library.', 'Dashboard, Assistant, Studies, Library, Fees, Requests, Bookings, Handbook', 'Built', C['green']),
        ('Staff', 'Works in one of four units: Student Services, Registrar, Finance or Library. Each unit sees only its own work.', 'Queue, Conversations, Unpaid fees, Library loans, Audit log', 'Built', C['green']),
        ('Instructor', 'Sees own classes, attendance and advisees. Sends absence warnings after a yes.', 'My classes, My advisees, Assistant', 'Built', C['green']),
    ]
    x = 96
    for t, b, p, st, col in cols:
        s.rect(x, y + 6, 408, 560, fill=C['bg'], stroke=C['border'], r=18)
        s.pill(x + 24, y + 30, st, fill=C['green_tint'] if col == C['green'] else C['amber_tint'], color=col, size=22, h=38)
        s.text(x + 24, y + 92, 360, t, size=32, weight=700, color=C['ink'], lh=1.15)
        yy2 = s.text(x + 24, y + 176 if len(t) < 16 else y + 214, 360, b, size=24, color=C['text'], lh=1.3)
        s.text(x + 24, yy2 + 22, 360, p, size=22, color=C['muted'], lh=1.3)
        x += 440
    kit.note_bar(s, y + 600, 'Main persona: Wai Yan Lynn, student 67111411, ICT, third year. Every student screenshot uses this student. The administrator view is planned for Project II.', size=26)

    # ------------------------------------------------------------------ 4 goals
    s, y = new(d, 'The research gave the interface three jobs', 'Design goals', 'Users', N(
        'Our survey of 17 university sites showed three problems. Each one became a design goal, and each goal has a screen you will see later.', prove='Survey of 17 sites, 5 and 6 October 2026: 13 of 17 take a request online, only 3 of 17 show the status.', mins=1.5))
    rows = [
        ['Problem the survey found', 'Design goal', 'Where you see it'],
        ['Services sit in separate systems', 'One place, one login, one assistant', 'Dashboard, the assistant button in the top bar'],
        ['Rules are hard to find inside PDFs', 'Search and cite the rule in plain words', 'Handbook search, answers with a source link'],
        ['Only 3 of 17 sites show request status', 'Always show where a request stands', 'Request timeline, notifications that open their page'],
        ['Case records are hard to share', 'One queue, one record, every change logged', 'Staff queue, takeover, audit log'],
    ]
    yy = s.table(96, y + 6, [520, 560, 648], rows, size=30, hsize=24, pad=28, minrow=110)
    kit.note_bar(s, yy + 50, 'Rule for the whole interface: the user should never wonder what happened, what is next or who did it.', size=28)


    # ================================================================== THE AGENT
    kit.section_slide(d, 1, 'The main feature: an assistant that acts', 'It does not only answer. It books, requests, renews and records, and it asks first.', notes=N('This is the heart of the project, so it comes first.', mins=0)).section = 'Agent'

    # gap
    s, y = new(d, 'The gap we found: chat exists everywhere, action exists nowhere', 'Why it matters', 'Agent', N(
        'We checked 17 university websites. 15 of 17 already have a chat or assistant. None of them cites the university rule in its answer, and none completes a request inside the chat. That is the gap, and it is what we built.', prove='Survey of 17 websites, 12 Thai and 5 international, checked 5 and 6 October 2026. C4 15 of 17, C5 0, C6 0, C7 0. Thai universities do run intent-based LINE bots, so we do not claim nobody built a chat.', mins=2))
    kit.big_number(s, 96, y + 6, 400, '15 / 17', 'have an assistant or chat channel', nsize=88, color=C['subtle'])
    kit.big_number(s, 520, y + 6, 400, '0 / 17', 'cite the university rule in the answer', nsize=88, color=C['red'])
    kit.big_number(s, 944, y + 6, 400, '0 / 17', 'complete a request inside the chat', nsize=88, color=C['red'])
    kit.big_number(s, 1368, y + 6, 456, '0 / 17', 'reach all services from one place', nsize=88, color=C['red'])
    s.bullets(96, y + 330, 1728, [
        ('What others do.', 'Answer from a list of questions a developer wrote in advance, then show a phone number or a link.'),
        ('What ours does.', 'Reads the real rule and quotes it, reads your own records, and changes them for you after you say yes.'),
        ('Fair note.', 'Thai universities already run LINE bots. They are intent based. We do not claim to be the first chat, only the first that acts with sources and a record.'),
    ], size=26, gap=16)

    # answer vs action levels
    s, y = new(d, 'Three levels of help, and we built all three', 'Capabilities', 'Agent', N(
        'Level one answers a rule question with a source. Level two reads the student own records. Level three changes something, and only after a yes. The word here is agent, because it picks a tool and runs it, it does not only talk.', prove='tools.py: 22 tool specs. 15 read, 7 write.', mins=2))
    cols = [('1  Answer', 'Reads the Student Handbook and quotes the section.', ['"How many books can I borrow?"', 'Reply: 5 books for 14 days, section 8.1, with a link'], C['teal_tint'], C['teal_200']),
            ('2  Look up', 'Reads your own records. Read only.', ['Balance, timetable, grades, loans, requests, bookings, library catalogue', 'Subject is always you'], C['bg'], C['border']),
            ('3  Act', 'Changes data after a typed yes, and logs it.', ['Book or cancel a room', 'Request a document', 'Renew a library loan', 'Staff: record a payment, send fee reminders'], C['amber_tint'], C['amber_200'])]
    x = 96
    for t, b, items, fill, st in cols:
        s.rect(x, y + 6, 552, 650, fill=fill, stroke=st, r=18)
        s.text(x + 28, y + 30, 496, t, size=36, weight=700, color=C['ink'])
        yy2 = s.text(x + 28, y + 90, 496, b, size=28, weight=600, color=C['teal_dark'], lh=1.3)
        s.bullets(x + 28, yy2 + 32, 496, items, size=28, gap=20)
        x += 588

    # tools by agent
    s, y = new(d, 'One supervisor, four specialist agents, 22 tools', 'Architecture', 'Agent', N(
        'The supervisor reads the message and the role and chooses one of four agents. Each agent owns a few tools. Read tools run at once. Write tools only propose a change. The role decides which tools exist for that person: a student never sees the staff tools, and a Library staff member never sees the fee tools.', prove='tools.py ToolSpec list: Knowledge 1, Records 13, Booking 3, Request 5. Student 13 tools, staff 6 tools split over four units, instructor 5 tools. search_handbook is shared.', mins=2.5))
    kit.box(s, 96, y + 10, 330, 110, 'Supervisor', 'reads role, chooses agent', fill=C['teal'], stroke=C['teal'], tcolor=C['white'], scolor='#CCFBF1', tsize=30, ssize=22)
    ag = [('Knowledge', 'search_handbook', 'read'), ('Records', 'balance, timetable, grades, loans, requests, bookings, catalogue, unpaid list, due loans, open requests, my classes, attendance, advisees', 'read'), ('Booking', 'find rooms, book, cancel', 'write'), ('Request', 'document request, renew loan, record payment, send reminders, absence warning', 'write')]
    ay = y + 10
    for n, tl, kind in ag:
        s.line(426, y + 65, 520, ay + 50, color=C['teal'], w=3, arrow=True)
        s.rect(520, ay, 1304, 100, fill=C['bg'] if kind == 'read' else C['amber_tint'], stroke=C['border'] if kind == 'read' else C['amber_200'], r=14)
        s.text(544, ay + 14, 240, n, size=28, weight=700, color=C['ink'])
        s.text(544, ay + 54, 240, 'read only' if kind == 'read' else 'proposes writes', size=22, color=C['muted'])
        s.text(800, ay + 28, 1000, tl, size=24, color=C['text'], lh=1.3)
        ay += 118
    rows = [['', 'Tools', 'Can change data?'], ['Student', '13', '4 writes: book, cancel, request, renew'], ['Staff, by unit', '6 over 4 units', '2 writes: record payment, send reminders (Finance, Student Services)'], ['Instructor', '5', '1 write: absence warning'], ['Administrator', 'planned', 'Project II']]
    s.table(96, y + 500, [440, 220, 1068], rows, size=24, hsize=22, pad=12, minrow=54)

    # staff units
    s, y = new(d, 'Each staff unit sees and does only its own work', 'Roles', 'Agent', N(
        'A library staff member must not see finance. So the account has a unit, and the unit decides the rights. The server refuses a page the unit does not own, the menu hides it, the assistant does not even get the tool, and the audit log is cut to the unit. Student Services is the front desk and keeps everything the prototype always gave to staff.', prove='rights.py: Student Services chats, requests, payments, audit. Registrar requests. Finance payments. Library library. routes_staff.py need(). 12 backend tests in test_units.py and 2 browser tests.', mins=2.5))
    rows = [['Unit', 'Can do', 'Menu', 'Cannot'],
            ['Student Services', 'Chats, document requests, payments, reminders, the whole audit log', 'Queue, Conversations, Unpaid fees, Audit log', 'Library loans'],
            ['Registrar', 'Document requests: review and mark ready', 'Queue (requests only), Audit log of requests', 'Chats, fees, loans'],
            ['Finance', 'Unpaid fees, record a payment, fee reminders', 'Unpaid fees, Audit log of payments', 'Chats, requests, loans'],
            ['Library', 'See loans that are due or overdue', 'Library loans, Audit log of loans', 'Chats, requests, fees']]
    yy = s.table(96, y + 6, [250, 640, 520, 318], rows, size=24, hsize=22, pad=14, minrow=84)
    s.bullets(96, yy + 30, 1728, [('Enforced on the server.', 'A hidden menu is not security. Another unit opening the address gets a 403 with a plain reason.'),
                                  ('Same rights for the assistant.', 'A Library staff member who asks about unpaid fees hears "That is not part of the work of Library. Ask Finance or Student Services." and the blocked call is logged.')], size=26, gap=14)

    s, y = new(d, 'The same console, a different menu for each unit', 'Roles', 'Agent', N(
        'Two real screens. Left, the Library account: loans due or overdue, with a late book in red. Right, the Finance account: unpaid fees and the total. Neither one shows chats or requests.', show='Left then right.', prove='Screenshots of the running app, sample data of 15 December 2026.', mins=1.5))
    s.device('fe/unit-library.png', 96, y + 6, 840, 'Library: loans, one overdue')
    s.device('fe/unit-finance.png', 984, y + 6, 840, 'Finance: unpaid fees, 50,000 THB open')
    kit.note_bar(s, y + 560, 'Each menu lists only the pages of the unit. Each account has an assistant that only offers the tools of the unit.', size=26)

    # instructor
    shot_slide(d, 'Agent', 'The instructor sees a class by attendance, against the 80 percent rule', 'Instructor', 'fe/in-class.png',
               [('The rule is on the page', 'Student Handbook 2.1: below 80 percent attendance, no final exam. Each student gets a status.'), ('Most at risk first', 'Below 80 percent, then at the limit, then on track. Missed dates are listed.'),
                ('Warn after a confirm', 'One button sends each student a message with their own numbers. A dialog asks first, and a student never gets the same warning twice in a day.'), ('Own classes only', 'Another instructor\'s class gives 404.')],
               'Dr. Adams, ICT440 Project Studio', N('The instructor account is a new role. Dr. Adams teaches ICT440 on Tuesday. The class page turns the handbook rule into a status per student, and one confirmed button warns the students at risk.', prove='teaching.py, routes_instructor.py, 10 backend tests in test_instructor.py and one browser test.', mins=2))

    s, y = new(d, 'A warning goes from the instructor to the student, with a reason', 'Instructor', 'Agent', N(
        'Left, the advisees page: grades, fees and attendance flags in one table. Right, what the student sees on the Studies page: the attendance card with the same numbers. The warning also arrives as a notification that opens this page. The instructor can do all of this in chat too: who is below 80 percent, then send a warning after a yes.', show='Left then right.', prove='routes_instructor.py advisees, routes_student.py studies attendance, tools.py class_attendance and propose_send_absence_warnings.', mins=2))
    s.device('fe/in-advisees.png', 96, y + 6, 840, 'Instructor: advisees with fees and flags')
    s.device('fe/in-student.png', 984, y + 6, 840, 'Student: the attendance card on Studies')
    kit.note_bar(s, y + 610, 'Instructor tools in chat: classes, who is below 80 percent, advisees, and an absence warning that waits for a yes. Five tools, one of them writes.', size=26)

    # how an action happens
    s, y = new(d, 'How one action happens: the model proposes, the code decides', 'Flow', 'Agent', N(
        'Follow one booking. The student asks in words. The supervisor picks the Booking agent. The tool finds free rooms and, when the student picks one, it only proposes the booking and the assistant asks for a yes. The yes is checked by plain code, not by the language model. Then one database transaction writes the booking and an audit record together.', prove='engine.py: a write only runs after a yes, and the code decides that, not the model. tools.py: apply_booking writes in one transaction and calls audit().', mins=3))
    kit.chain(s, 96, y + 20, 1728, [('Message', 'a room for 6 on Thursday'), ('Supervisor', 'chooses the Booking agent'), ('Tool proposes', 'nothing is written'), ('Asks', 'Reply yes to confirm'), ('Code checks', 'only a clear yes passes'), ('One transaction', 'booking + audit record')], gap=36, h=190, size=22, tsize=24)
    s.text(96, y + 260, 1728, 'WHAT KEEPS IT SAFE', size=22, weight=700, color=C['teal'], tracking=2)
    s.bullets(96, y + 306, 1728, [
        ('The yes is strict.', 'Only words like yes, ok, confirm pass. A number, a question or any other word is not a yes. "No" or "cancel" drops the waiting action.'),
        ('Subject from the sign-in.', 'Tools take who you are from your login, never from the message text. A student cannot ask about another student.'),
        ('Rules run in code.', 'Room capacity, clashes, renewal limits and the double-payment check are code, not model opinion.'),
        ('Two students, one slot.', 'The second one gets "taken a moment ago" and three alternatives, not an error.'),
    ], size=30, gap=24)

    # screenshots: student action
    s, y = new(d, 'Student action: from a sentence to a booking, with proof', 'In the product', 'Agent', N(
        'Left, the assistant asks for a yes. Right, after the yes, the booking is written and the panel shows the three steps: supervisor, booking, audit. The student never filled a form.', show='Left then right.', prove='Real screenshots of the running app, scripted mode, Tuesday 15 December 09:00 demo clock.', mins=2))
    s.device('fe/act-propose-c.png', 96, y + 6, 840, 'Before the yes: the assistant proposes and waits')
    s.device('fe/act-done-c.png', 984, y + 6, 840, 'After the yes: written once, logged once')
    kit.note_bar(s, y + 668, 'Panel on the right of the chat: Supervisor, Booking "wrote the booking in one transaction", Audit "logged the change with your student ID".', size=24)

    # staff action
    shot_slide(d, 'Agent', 'Staff action: record a payment in one sentence, rights shown', 'In the product', 'fe/act-staff-done-c.png',
               [('Natural sentence', 'The staff member types the student, the ID and what happened.'), ('Reads first', 'The assistant read the open charge and said what it would change before it asked.'),
                ('Guards against doubles', 'If a payment record already exists it refuses to write a second one.'), ('Your rights panel', 'Role, what you can read, what you can change, what you cannot read. The limit is visible.')],
               'Staff assistant after a yes', N('The same pattern for staff. The rights panel tells the staff member what the assistant can do for their role. The audit record carries their name and time.', prove='tools.py run_propose_record_payment and apply_record_payment; the double-payment refusal is in the code.', mins=2))

    # human handoff
    s, y = new(d, 'When the assistant should not act, it hands over to a person', 'Capabilities', 'Agent', N(
        'Two cases always go to a person. A payment slip: the assistant does not read it and does not judge money. And any chat a staff member takes over: while they own it, the assistant is silent. A person can release the chat back.', prove='engine.py: store the message, stop if a person owns the chat, hand a payment slip to staff. Decision of 16 October 2026.', mins=2))
    rows = [['Situation', 'What the assistant does', 'Who decides'],
            ['Student sends a payment slip photo', 'Says thanks, does not read the photo, passes the chat to Student Services', 'A staff member'],
            ['A staff member takes over a chat', 'Stops replying while the staff member owns it', 'The staff member'],
            ['The staff member releases the chat', 'Starts replying again', 'The staff member'],
            ['The assistant is busy or the model is down', 'Says so and points to Student Services', 'A staff member'],
            ['A rule says no (room too small, loan limit)', 'Explains why and offers the nearest option', 'The rules in code']]
    yy = s.table(96, y + 6, [560, 800, 368], rows, size=24, hsize=22, pad=14, minrow=64)
    kit.note_bar(s, yy + 30, 'The agent never decides on money. Staff check the slip, then record it with the assistant, which asks for a yes and writes an audit record.', size=26)

    # human-AI guidelines
    s, y = new(d, 'Designing for an agent: seven Human-AI guidelines, seven screens', 'UX of agents', 'Agent', N(
        'A chat that acts needs different design than a chat that answers. Microsoft researchers published 18 guidelines for human-AI interaction in 2019. We checked ours against seven of them and name the screen for each. We did not test these with users yet.', prove='Amershi et al., Guidelines for Human-AI Interaction, CHI 2019. G1, G7, G9, G10, G11, G16, G17. Screens in this deck.', mins=2.5))
    rows = [['Guideline', 'In our product'],
            ['G1 Make clear what it can do', 'Quick-question chips, the Help command, "Your rights" panel for staff'],
            ['G7 Efficient invocation', 'The lime assistant button on every portal page, opens as a pop-up'],
            ['G9 Efficient correction', 'Answer "no" or "cancel" and the waiting action is dropped; New chat'],
            ['G10 Scope services when in doubt', 'Hand the chat to a person instead of guessing'],
            ['G11 Make clear why', '"What the assistant did": supervisor, agent, rule quoted, audit'],
            ['G16 Convey consequences', '"I will book Library Room B2, 13:00 to 15:00, for 6 people. Reply yes to confirm."'],
            ['G17 Global controls', 'Dark and light, full page or pop-up, scripted or live mode on the server']]
    s.table(96, y + 4, [620, 1108], rows, size=27, hsize=22, pad=16, minrow=84)

    # scripted vs live
    s, y = new(d, 'Two brains, one set of rules: scripted for the demo, live for the real thing', 'Modes', 'Agent', N(
        'The tools and the yes gate are the same in both modes. Only the part that chooses a tool differs. Scripted is deterministic, so the demo cannot surprise us. Live uses a hosted language model on the free tier, capped at 40 calls a day. The server runs in auto mode: it falls back to scripted when the live model is not available.', prove='brains.py ScriptedBrain and LiveBrain; agent.py LangGraph supervisor; config.py daily cap 40; /api/health reports assistant_mode auto. Evaluation of 13 December: scripted routing 79 percent (target 90), handbook end to end 64 percent (target 80), live 80 percent on a sample of 30.', mins=2.5))
    s.rect(96, y + 6, 840, 380, fill=C['bg'], stroke=C['border'], r=18)
    s.text(124, y + 28, 780, 'Scripted brain', size=32, weight=700, color=C['ink'])
    s.bullets(124, y + 84, 780, ['Rules and patterns, no model call', 'Same answer every time', 'Needs no key, no quota', 'Used for tests and a safe demo'], size=28, gap=16)
    s.rect(984, y + 6, 840, 380, fill=C['teal_tint'], stroke=C['teal_200'], r=18)
    s.text(1012, y + 28, 780, 'Live brain', size=32, weight=700, color=C['teal_dark'])
    s.bullets(1012, y + 84, 780, ['LangGraph supervisor, one model call per message', 'Free hosted model, 40 calls a day', 'Understands free wording', 'Validator checks tool arguments first'], size=28, gap=16)
    kit.note_bar(s, y + 420, 'Same below both: the 22 tools, the role filter, the strict yes, one transaction, the audit record.', size=28)
    s.text(96, y + 560, 1728, 'Measured on 13 December: scripted routing 79 percent against a target of 90, live 80 percent on a sample of 30. The targets are not met yet, and the labels still need a second rater.', size=24, color=C['muted'], lh=1.3)

    # channels
    s, y = new(d, 'The same assistant on the web, LINE and Telegram, in plain text', 'Channels', 'Agent', N(
        'Students already use LINE and Telegram. The same assistant answers there, through a self-hosted Chatwoot. On those channels it sends only plain text and the user types yes. The rich cards live in the web portal. A student links a chat with a code from the Profile page.', prove='CLAUDE.md section 0 and 5: Chatwoot agent bot, plain text only, link code in Profile.', mins=1.5))
    cols = [('Web portal', ['Full page and pop-up', 'Trace panel, chips, source links', 'Cards and tables around it']), ('LINE and Telegram', ['Plain text only', 'The user types yes', 'A student can send a photo of a slip']), ('Staff', ['Our staff console', 'Take over, reply, release', 'Chatwoot admin stays with IT'])]
    x = 96
    for t, items in cols:
        s.rect(x, y + 6, 552, 420, fill=C['bg'], stroke=C['border'], r=18)
        s.text(x + 28, y + 30, 496, t, size=32, weight=700, color=C['teal'])
        s.bullets(x + 28, y + 96, 496, items, size=30, gap=22)
        x += 588
    kit.note_bar(s, y + 470, 'One conversation history across all three. Link a chat once, then the assistant knows who you are on every channel.', size=26)

    # ------------------------------------------------------------------ section
    kit.section_slide(d, 2, 'Visual foundations', 'Tokens, colour, type and space come first. Pages come after.', notes=N('Foundations first.', mins=0)).section = 'Foundations'

    # ------------------------------------------------------------------ 6 tokens
    s, y = new(d, 'Every colour, size and space is a design token', 'Foundations', 'Foundations', N(
        'We built the design system in Figma first, then copied the same names into the code. A token has three layers: a raw value, a meaning and a component use. Change one value and the whole product follows, including dark mode.', prove='Figma library v1.4.0: 79 primitives, 37 semantic, 392 component variables. CSS holds the semantic layer in app/frontend/src/index.css.', mins=2))
    bx = [('Raw value', '#0F766E', 'teal 700, one of 79 primitives'), ('Meaning', 'color/primary', 'one of 37 semantic names, light and dark'), ('Component use', 'button/primary/bg', 'one of 392 component variables'), ('In the code', 'bg-primary', 'Tailwind class that reads var(--primary)')]
    x = 96
    for i, (a, b, c) in enumerate(bx):
        s.rect(x, y + 6, 390, 250, fill=C['bg'] if i != 1 else C['teal_tint'], stroke=C['border'] if i != 1 else C['teal_200'], r=16)
        s.text(x + 20, y + 28, 350, a.upper(), size=22, weight=700, color=C['teal'], tracking=2)
        s.text(x + 20, y + 80, 350, b, size=32, weight=700, color=C['ink'], lh=1.15)
        s.text(x + 20, y + 170, 350, c, size=24, color=C['muted'], lh=1.3)
        if i < 3:
            s.line(x + 396, y + 130, x + 462, y + 130, color=C['teal'], w=4, arrow=True)
        x += 446 if i < 3 else 0
    kit.big_number(s, 96, y + 300, 400, '79', 'raw colours', nsize=96)
    kit.big_number(s, 520, y + 300, 400, '37', 'meaning names with a light and a dark mode', nsize=96)
    kit.big_number(s, 944, y + 300, 400, '392', 'component variables', nsize=96)
    kit.big_number(s, 1368, y + 300, 456, '2', 'themes, one switch', nsize=96)
    kit.note_bar(s, y + 590, 'Why it matters: a rule such as "text on a primary button is white" is written once and every button obeys it.', size=26)

    # ------------------------------------------------------------------ 7 colour
    s, y = new(d, 'Colour follows three rules, so the screen stays calm', 'Foundations', 'Foundations', N(
        'Teal is the brand and the main action. Charcoal is the second voice. Lime is the accent and we use it once per screen so the eye knows where to go. Status colours always come with an icon or a word, so colour is never the only signal.', prove='Option 10 of 30 theme drafts, chosen on 12 October 2026. Tokens in index.css.', mins=1.5))
    sw = [('Primary teal', '#0F766E', '#FFFFFF'), ('Charcoal', '#27272A', '#FFFFFF'), ('Accent lime', '#A3E635', '#1A2E05'), ('Success', '#15803D', '#FFFFFF'), ('Warning', '#B45309', '#FFFFFF'), ('Danger', '#B91C1C', '#FFFFFF'), ('Info', '#1D4ED8', '#FFFFFF')]
    x = 96
    for n, hx, fg in sw:
        s.rect(x, y + 6, 226, 150, fill=hx, r=14)
        s.text(x + 14, y + 22, 200, n, size=24, weight=700, color=fg, lh=1.2)
        s.text(x + 14, y + 112, 200, hx, size=22, color=fg, lh=1.2)
        x += 250
    s.text(96, y + 200, 1728, 'THREE RULES', size=22, weight=700, color=C['teal'], tracking=2)
    s.bullets(96, y + 244, 1728, [
        ('Lime is a fill with dark text.', 'Never lime text and never a thin lime line on white, because it fails contrast.'),
        ('One lime element per screen.', 'It marks the assistant button. This is the Von Restorff effect: the different thing gets noticed.'),
        ('Status is never colour alone.', 'Success has a check icon, warning and danger have a word and an icon. People with colour blindness read the same message.'),
        ('Dark mode is a token swap, not a second design.', 'The secondary colour turns light grey, because charcoal vanishes on a dark background.'),
    ], size=26, gap=16)

    # ------------------------------------------------------------------ 8 contrast
    s, y = new(d, 'Contrast is calculated, not guessed', 'Foundations', 'Foundations', N(
        'WCAG defines contrast as a formula. We ran the formula on the real token pairs in both themes. Every text pair is above 4.5 to 1, and the lowest control outline is 3.67 to 1, above the 3 to 1 rule for controls.', prove='Computed from the token values in index.css with the WCAG 2.2 formula, 14 December 2026.', mins=2))
    s.rect(96, y + 6, 1728, 126, fill=C['teal_tint'], stroke=C['teal_200'], r=14)
    s.text(124, y + 22, 1672, 'L = 0.2126 R + 0.7152 G + 0.0722 B   (each colour channel linearised first)', size=28, weight=700, color=C['teal_dark'], lh=1.2)
    s.text(124, y + 66, 1672, 'Contrast ratio = (L1 + 0.05) / (L2 + 0.05)   ·   AA needs 4.5 for text, 3 for large text and control outlines', size=26, weight=600, color=C['ink'], lh=1.2)
    rows = [['Pair', 'Light', 'Dark', 'Needs'],
            ['Body text on the page', '16.97', '19.06', '4.5'],
            ['Muted text on a card', '7.73', '6.91', '4.5'],
            ['Text on the primary button', '5.47', '10.69', '4.5'],
            ['Text on the lime button', '9.69', '9.69', '4.5'],
            ['Success, warning, danger pills', '6.37 to 6.80', '8.51 to 10.62', '4.5'],
            ['Input outline on a card', '4.83', '3.67', '3.0']]
    s.table(96, y + 160, [760, 300, 300, 200], rows, size=28, hsize=22, pad=16, minrow=66)
    kit.note_bar(s, y + 160 + 7 * 66 + 30, 'Lowest text ratio 5.47. Lowest control ratio 3.67. No pair fails.', size=26)

    # ------------------------------------------------------------------ 9 type
    s, y = new(d, 'One font, seven sizes, steps of about 1.25', 'Foundations', 'Foundations', N(
        'Inter is the only typeface. The scale is 12, 14, 16, 20, 24, 32 and 40. From 16 upward each step is about one quarter bigger, a major third scale. Body text has a line height of 1.5 for reading and headings 1.2 so they stay tight.', prove='Text styles in index.css match the 11 Inter styles of the Figma library.', mins=1.5))
    rows = [['Style', 'Size', 'Line height', 'Weight', 'Used for'],
            ['Display 40', '40 px', '1.2', '600', 'Page titles on the public site'],
            ['Heading 32', '32 px', '1.2', '600', 'Page titles in the portal, big numbers'],
            ['Heading 24', '24 px', '1.2', '600', 'Section titles, stat values on a phone'],
            ['Heading 20', '20 px', '1.2', '600', 'Card and dialog titles'],
            ['Body 16 and 14', '16 and 14 px', '1.5', '400', 'Reading text, table cells'],
            ['Label 16, 14, 12', '16, 14, 12 px', '1.5', '600', 'Buttons, tabs, form labels'],
            ['Overline 12', '12 px', '1.5', '600', 'Table headers, uppercase with 0.06 em tracking']]
    yy = s.table(96, y + 6, [330, 250, 220, 170, 758], rows, size=26, hsize=22, pad=16, minrow=70)
    kit.note_bar(s, yy + 28, 'Ratios from 16 up: 20 / 16 = 1.25, 24 / 20 = 1.2, 32 / 24 = 1.33, 40 / 32 = 1.25. Weight and size carry the hierarchy, not decoration.', size=26)

    # ------------------------------------------------------------------ 10 space
    s, y = new(d, 'Space comes from a 4 and 8 point grid', 'Foundations', 'Foundations', N(
        'Every gap is a multiple of 4 pixels, mostly 8. Equal rhythm is what makes a page feel ordered without the user noticing. Corner radius has three sizes and there are two shadows.', prove='Tailwind spacing unit is 4 px. Figma Spacing collection has 11 steps up to 64. Radius 4, 8, 12.', mins=1.5))
    steps = [4, 8, 12, 16, 24, 32, 48, 64]
    x = 96
    for v in steps:
        s.rect(x, y + 20, v * 2, v * 2, fill=C['teal'], r=3)
        s.text(x, y + 20 + v * 2 + 14, v * 2 + 30, f'{v}', size=24, weight=700, color=C['ink'], align='l', lh=1.2)
        x += v * 2 + 40
    s.text(96, y + 220, 900, 'Spacing steps in px, drawn at 2x', size=22, color=C['muted'])
    # radius
    for i, (r, n) in enumerate([(4, 'radius sm 4'), (8, 'radius md 8'), (12, 'radius lg 12')]):
        s.rect(1100 + i * 240, y + 20, 200, 110, fill=C['teal_tint'], stroke=C['teal'], r=r * 2)
        s.text(1100 + i * 240, y + 142, 200, n, size=22, color=C['muted'], align='c')
    rows = [['Breakpoint', 'Width', 'What changes'],
            ['Phone', 'under 640 px', 'One column, menu opens as a panel, stat cards in two columns, tables become cards'],
            ['Tablet', '640 to 1023 px', 'Two columns, labels and notes grow'],
            ['Desktop', '1024 px and up', 'Full top navigation, three column stat grid, side panels']]
    s.table(96, y + 290, [260, 300, 1168], rows, size=24, hsize=22, pad=16, minrow=62)
    s.text(96, y + 590, 1728, 'Two shadows only: small for cards at rest, medium for cards on hover and for dialogs. A hover lift is 2 px and is switched off for users who ask for reduced motion.', size=26, color=C['text'], lh=1.3)

    # ------------------------------------------------------------------ 11 dark
    s, y = new(d, 'Dark mode is a first-class theme', 'Foundations', 'Foundations', N(
        'The same page in both themes. The switch is in the top bar, it remembers the choice, and the contrast numbers on the contrast slide hold in both.', show='Light on the left, dark on the right.', prove='Both themes scanned by axe on 26 pages with no violation.', mins=1))
    s.device('fe/dashboard.png', 96, y, 840, 'Light')
    s.device('fe/dark-dashboard.png', 984, y, 840, 'Dark')
    kit.note_bar(s, y + 590, 'The accent lime stays the same in both themes. Success, warning and danger swap to lighter tones so they stay above 4.5 to 1 on dark.', size=24)

    # ------------------------------------------------------------------ section laws
    kit.section_slide(d, 3, 'Laws and theories', 'Each law is stated in plain words, then shown in the product.', notes=N('Now the theory.', mins=0)).section = 'Laws'

    # ------------------------------------------------------------------ 13 overview
    s, y = new(d, 'Ten ideas, and the place each one lives in the product', 'Theory map', 'Laws', N(
        'Here is the whole map on one slide. The next slides take the important ones one by one and show the proof.', mins=1))
    rows = [['Idea', 'In plain words', 'Where it is in the product'],
            ["Fitts's law", 'Big and near is easy to hit', '44 px touch targets, whole cards are links'],
            ["Hick's law", 'More choices means slower choice', '6 to 7 menu items, filters before long lists'],
            ["Miller's law", 'People hold about 7 things', 'Dashboard in two small groups, paging'],
            ['Gestalt', 'We group by closeness and shape', 'Cards, equal gaps, table rows'],
            ['Von Restorff', 'The odd one out is remembered', 'One lime button for the assistant'],
            ['Doherty threshold', 'Answer fast or show progress', 'Skeletons, typing dots, the trace panel'],
            ["Jakob's law", 'Users expect what they know', 'Top nav, standard forms, .ics calendar file'],
            ['Error prevention', 'Stop the mistake, not blame it', 'A yes before every write, safe focus in dialogs'],
            ['Nielsen heuristics', 'Ten checks for a usable screen', 'The checklist slide maps all ten'],
            ['WCAG 2.2', 'Everyone can perceive and operate', 'Axe found 0 violations on 26 pages']]
    s.table(96, y - 4, [340, 560, 828], rows, size=26, hsize=22, pad=12, minrow=62)

    # ------------------------------------------------------------------ Fitts
    s = law_slide(d, "Fitts's law: make the target big and close", "Law 1 of 8", 'The time to reach a target grows with the distance to it and shrinks with its width. On a touch screen a small target is also a missed target.',
                  ('T = a + b log2( D / W + 1 )', 'T time to hit, D distance, W width of the target'),
                  [('Audit first.', 'We measured every tappable element on 15 pages at 390 px wide with touch on: 241 of 256 were under 44 px.'),
                   ('Fix in one place.', 'Under a coarse pointer every button, field, icon link, menu link and footer link now has a target of at least 44 by 44 px.'),
                   ('Whole card is the target.', 'Quick actions and stat cards are links on the full card, not on the small label.'),
                   ('Result.', 'After the fix 57 of 265 are under 44 px. They are text links inside sentences, which WCAG 2.5.8 allows, and the hidden skip link.')],
                  'Measured before and after, same 15 pages: 94 percent of targets were too small, now none of the buttons, fields or menu items are.',
                  notes=N('Fitts says the time to hit a target depends on distance and size. A phone user has a thumb, not a cursor. We measured, found nearly everything under 44 pixels, and fixed it with one rule in the style sheet and one change to the button class. Inline text links stay small, which is allowed.', show='The two numbers on the bottom bar.', prove='Playwright audit, touch emulation, 390 px, 15 pages: before 241 of 256, after 57 of 265. Rule is in index.css under pointer: coarse.', mins=2))

    # ------------------------------------------------------------------ Hick
    s = law_slide(d, "Hick's law: fewer choices, faster choice", "Law 2 of 8", 'The time to choose rises with the number of options, and each added option costs less than the one before it.',
                  ('T = b log2( n + 1 )', 'n options. 7 options: 3.0 bits. 40 options: 5.4 bits.'),
                  [('Short menus.', 'Public site 6 items, student portal 7, staff console 6. None passes 7.'),
                   ('Group, then list.', 'The library has 40 books. It shows 5 field filters first, then 12 books per page with "Show 12 more".'),
                   ('Four quick actions.', 'The dashboard offers the four things students do most, not every service.'),
                   ('Progressive disclosure.', 'FAQ answers open on request. Details of a request sit one click behind its row.')],
                  'Choosing one of 40 books costs about 5.4 bits. Pick one of 5 fields first (2.6 bits), then about 8 books (3.2 bits).',
                  notes=N('Hick says more options slow the choice. Our menus stay at seven or fewer. The library is the best example: forty books are not shown as one long list. The student picks a field, then sees a first page.', prove='Counts from AppShell.tsx, StaffShell.tsx, Public.tsx. Bits are log2(n+1).', mins=1.5))

    # ------------------------------------------------------------------ Miller
    s = law_slide(d, "Miller's law and chunking: group into small sets", "Law 3 of 8", 'People hold about seven items in mind at once. We read faster when information comes in small labelled chunks.',
                  ('7 ± 2 items', 'Chunk by meaning, label every chunk'),
                  [('Dashboard in four chunks.', 'Needs your attention (2 items), quick actions (4), numbers (6 cards), my requests.'),
                   ('One idea per card.', 'A stat card holds a label, one number and one note.'),
                   ('Handbook in chapters.', '21 sections sit under chapter buttons and a search box, with a live count.'),
                   ('Count is announced.', '"Showing 12 of 40 books" and "1 of 21 sections" tell the user where they are.')],
                  'The user never meets a wall of items. Every list has a count, a group or a next step.',
                  notes=N('Miller is often quoted as seven plus or minus two. The point for us is chunking. The dashboard is four chunks, each with a heading. Long lists have a count so the user knows how much is left.', prove='Dashboard.tsx, Library.tsx, Handbook.tsx.', mins=1.5))

    # ------------------------------------------------------------------ Gestalt
    s, y = new(d, 'Gestalt principles: the eye groups things for us', 'Law 4 of 8', 'Laws', N(
        'Gestalt is a set of rules about how the eye groups what it sees. On the dashboard, closeness groups the attention items, similar cards read as a set, and the card border makes a clear region.', show='The dashboard with four numbered callouts.', mins=2))
    s.device('fe/dashboard.png', 96, y, 1120, 'Student dashboard, 1440 px wide')
    x = 1260
    yy = y + 6
    for i, (t, b) in enumerate([('Proximity', 'The two attention items sit close together and far from the quick actions.'),
                                ('Similarity', 'All six number cards share one size, border and type, so they read as one set.'),
                                ('Common region', 'A border and a white card make each group a clear box on the grey page.'),
                                ('Continuity', 'Equal gaps of 12 and 16 px make straight lines the eye follows down the page.')], 1):
        yy = s.callout(x, yy, 1824 - x, i, t, b, size=24) + 28

    # ------------------------------------------------------------------ Von Restorff
    s, y = new(d, 'Von Restorff and hierarchy: one thing stands out', 'Law 5 of 8', 'Laws', N(
        'When one item differs, people remember it. The lime button is the only lime on the screen, and it is the assistant, our main idea. Size, weight and colour then tell the eye what to read first.', show='The lime button at the top right.', mins=1.5))
    s.device('fe/assistant.png', 96, y, 1120, 'Assistant page, student view')
    x = 1260
    yy = y + 6
    for i, (t, b) in enumerate([('One accent', 'Lime marks the assistant entry and nothing else, in every portal screen.'),
                                ('Answer first', 'The reply is the largest text in the card. The source link is smaller and underlined.'),
                                ('Quiet side panel', '"What the assistant did" is small grey text. It is there for trust, not for attention.'),
                                ('Own colour for user', 'The student bubble is teal, the assistant bubble is white. Who said what is never in doubt.')], 1):
        yy = s.callout(x, yy, 1824 - x, i, t, b, size=24) + 28

    # ------------------------------------------------------------------ Doherty
    s = law_slide(d, 'Doherty threshold and feedback: never leave the user guessing', "Law 6 of 8", 'People stay in flow when the system answers within about 400 ms. If it takes longer, show that work is happening.',
                  ('Response under 0.4 s', 'Or show progress: skeleton, spinner, text'),
                  [('Fast base.', 'A request to the live server answers in 50 to 150 ms in our check.'),
                   ('Skeletons.', 'Lists and tables show grey placeholder rows while data loads, so the layout does not jump.'),
                   ('Typing dots.', 'The assistant shows three dots while a reply is pending.'),
                   ('Trace panel.', '"What the assistant did" lists which agent ran and which rule it quoted.'),
                   ('Photos reserve space.', 'Every photo has width and height, so nothing shifts when it loads.')],
                  'Three kinds of feedback: it is loading, it is thinking, here is what it did.',
                  notes=N('Doherty says a system should answer within about 400 milliseconds. Our server answers a simple request in 50 to 150 milliseconds. A model reply takes longer, so we show typing dots and then a trace of the steps.', prove='curl timing of the health check on the live server, 14 December: 0.05 to 0.14 s. Skeleton in ui.tsx, typing in Chat.tsx.', mins=1.5))

    # ------------------------------------------------------------------ Jakob
    s = law_slide(d, "Jakob's law: look like the sites users already know", "Law 7 of 8", 'Users spend most of their time on other sites. They expect ours to work the same way.',
                  ('Familiar beats clever', 'Borrow patterns, add ours only where needed'),
                  [('Navigation.', 'A top bar for the portal and a side list for the staff console, as in most web apps.'),
                   ('Forms.', 'Visible labels, inline error text, a Send button that is off until there is text.'),
                   ('Chat.', 'Message bubbles on two sides, timestamps, a text box at the bottom, as in LINE and Telegram.'),
                   ('Standard files.', 'A booking downloads as a normal .ics file that any calendar app opens.'),
                   ('Bell and avatar.', 'A bell with a dot for notifications and initials for the account.')],
                  'We invented one thing: the agent trace panel. Everything else follows a pattern the user already knows.',
                  notes=N('Jakob says users prefer what they already know. We copied navigation, forms and chat from products they use every day.', mins=1))

    # ------------------------------------------------------------------ Error prevention
    s = law_slide(d, 'Error prevention: stop the mistake before it happens', "Law 8 of 8", 'It is better to design away an error than to explain it. Dangerous actions need an explicit step.',
                  ('Prevent, then recover', 'Nielsen heuristics 5 and 9'),
                  [('A yes before every write.', 'The assistant never changes data on its own. It asks and waits for a typed yes.'),
                   ('Dialog with a safe default.', 'Cancel is focused first. Escape closes. Tab stays inside the dialog.'),
                   ('Disabled when invalid.', 'Send is off for an empty message. A slot that is taken or too small cannot be chosen.'),
                   ('Inline error text.', 'A field error sits next to the field, with an icon and words, not only a red border.'),
                   ('Everything is logged.', 'The staff audit log lists who did what and when, 14 records in the demo.')],
                  'Two layers: stop the mistake, then make it traceable.',
                  notes=N('Error prevention is the strongest design move. Our rule is that a write always needs a yes. The dialog focuses the safe button first. Every change leaves an audit record.', prove='Dialog in ui.tsx, test in ui.test.tsx, audit table seeded with 14 records.', mins=1.5))

    # ------------------------------------------------------------------ Nielsen 10
    s, y = new(d, "Nielsen's ten heuristics, one example each", 'Checklist', 'Laws', N(
        'Ten rules of thumb that expert reviewers use. For each one we can point to one thing on screen.', mins=2))
    rows = [['#', 'Heuristic', 'Example in our product'],
            ['1', 'Visibility of system status', 'Request timeline, typing dots, "Showing 12 of 40"'],
            ['2', 'Match the real world', 'Plain words: "Pay now", "Collect it at the Registrar"'],
            ['3', 'User control and freedom', 'New chat, Cancel in every dialog, Escape closes'],
            ['4', 'Consistency and standards', 'One shell, one card, one button style, one status pill'],
            ['5', 'Error prevention', 'A yes before every write, disabled Send'],
            ['6', 'Recognition over recall', 'Quick-question chips, filters, visible labels'],
            ['7', 'Flexibility and efficiency', 'Same task by page or by chat, skip link, search'],
            ['8', 'Minimal design', 'One accent, short pages, no decoration'],
            ['9', 'Help with errors', 'Error state with a retry button, empty states say what to do'],
            ['10', 'Help and documentation', 'Handbook with search, cited sources, demo labels']]
    s.table(96, y - 4, [80, 560, 1088], rows, size=26, hsize=22, pad=12, minrow=68, first_bold=False)

    # ------------------------------------------------------------------ section access
    kit.section_slide(d, 4, 'Accessibility', 'WCAG 2.2 level AA is the bar. A scanner checks it on every build.', notes=N('Accessibility.', mins=0)).section = 'Access'

    # ------------------------------------------------------------------ WCAG
    s, y = new(d, 'WCAG 2.2 AA: perceivable, operable, understandable, robust', 'Standard', 'Access', N(
        'WCAG is built on four principles, POUR. Here is what we did for each one.', prove='Code in ui.tsx, AppShell.tsx, index.css.', mins=2))
    cols = [('Perceivable', ['Text contrast 4.5 to 1 or more, controls 3 to 1', 'Photos have alt text', 'Status uses icon and word, not colour alone', 'Reflows to 390 px without sideways scroll']),
            ('Operable', ['Everything works with a keyboard', 'Skip link to the main content', 'Focus ring 2 px, never removed', 'Touch targets 44 px', 'Reduced motion is respected']),
            ('Understandable', ['Page title names each page', 'Labels above every field', 'Errors say what to do', 'Same layout on every page', 'Plain English, English and Thai planned']),
            ('Robust', ['Real HTML: nav, main, button, table', 'ARIA only where HTML is not enough', 'Dialog traps focus and returns it', 'Live regions for counts and results'])]
    x = 96
    for t, items in cols:
        s.rect(x, y + 6, 408, 640, fill=C['bg'], stroke=C['border'], r=16)
        s.text(x + 24, y + 28, 360, t, size=30, weight=700, color=C['teal'], lh=1.2)
        s.bullets(x + 24, y + 90, 360, items, size=26, gap=22)
        x += 440

    # ------------------------------------------------------------------ axe
    s, y = new(d, 'A scanner checks it, and a person can use the keyboard', 'Evidence', 'Access', N(
        'We ran the axe accessibility scanner on 26 pages in both themes. It found no violations. The scanner catches about a third of real problems, so we also tested the keyboard path by hand and in the browser tests.', prove='axe-core run on 14 December 2026, scripts in the session scratchpad; Playwright tests.', mins=1.5))
    kit.big_number(s, 96, y + 6, 400, '0', 'axe violations on 26 pages', nsize=130)
    kit.big_number(s, 520, y + 6, 400, '2', 'themes scanned, light and dark', nsize=130)
    kit.big_number(s, 944, y + 6, 400, '10', 'live regions that announce results', nsize=130)
    kit.big_number(s, 1368, y + 6, 456, '3.67', 'lowest contrast of a control, needs 3', nsize=130)
    s.bullets(96, y + 320, 1728, [
        ('Skip link.', 'The first Tab on any page offers "Skip to the main content".'),
        ('Focus.', 'A 2 px teal ring shows on every control, and a dialog gives focus back to the button that opened it.'),
        ('Motion.', 'With "reduce motion" on, animation lasts 0.01 ms, so nothing slides.'),
        ('Honest limit.', 'A scanner cannot judge meaning. A screen reader pass by a real user is still on our list.'),
    ], size=28, gap=22)

    # ------------------------------------------------------------------ section screens
    kit.section_slide(d, 5, 'Screens and features', 'Every area, with a screenshot of the running app.', notes=N('Now the screens.', mins=0)).section = 'Screens'

    # ------------------------------------------------------------------ IA
    s, y = new(d, 'Information architecture: 38 routes in three zones', 'Structure', 'Screens', N(
        'One React app holds three zones. The public site needs no login. The student portal and the staff console need a login and are gated by role. The handbook is open to both. Page names are plain nouns.', prove='App.tsx has 38 routes. Student menu 7 items, staff menu 6, public menu 6.', mins=1.5))
    zones = [('Public site, no login', ['Home', 'Programs', 'Admissions', 'News and articles', 'Campus', 'Contact', 'Academic calendar', 'Log in'], C['panel']),
             ('Student portal', ['Dashboard', 'Assistant', 'Studies', 'Library', 'Fees', 'My requests (+ detail)', 'My bookings (+ new, detail)', 'Notifications', 'Profile'], C['teal_tint']),
             ('Staff console', ['Queue', 'Conversations (+ detail)', 'Ask the assistant', 'Request state', 'Audit log', 'Profile'], C['amber_tint'])]
    x = 96
    for t, items, fill in zones:
        s.rect(x, y + 6, 552, 660, fill=fill, stroke=C['border'], r=16)
        s.text(x + 24, y + 28, 504, t, size=30, weight=700, color=C['ink'], lh=1.2)
        yy = y + 90
        for it in items:
            s.rect(x + 24, yy, 504, 52, fill=C['bg'], stroke=C['border'], r=10)
            s.text(x + 44, yy + 10, 470, it, size=24, color=C['text'], lh=1.2)
            yy += 62
        x += 588
    s.text(96, y + 690, 1728, 'The Handbook is shared by the student and the staff shell, and the assistant opens as a pop-up over any page.', size=24, color=C['muted'])

    # ------------------------------------------------------------------ public home
    shot_slide(d, 'Screens', 'Public site: the front door answers "what is this and how do I start?"', 'Public', 'fe/home.png',
               [('Clear promise', 'One headline, two actions: log in or browse programs.'), ('Real photos', '16 campus and news photos, compressed to webp.'),
                ('Trust', 'Student voices and news with dates, all marked as sample.'), ('Same top bar', 'Six links, theme switch and Log in. No menu hunting.')],
               'Home page, 1440 px', N('The home page for a guest. It has one job: get the visitor to a program or to the login.', mins=1))

    # ------------------------------------------------------------------ admissions etc
    s, y = new(d, 'Admissions, calendar and contact: pages guests actually need', 'Public', 'Screens', N(
        'These three pages were added after our gap review. A visitor needs to know how to apply, when terms run, and who to ask. Each is built from the same card and table parts.', prove='Admissions: 4 steps, 3 rounds, 6 FAQ. Calendar: 16 dates in 3 blocks. Contact: 6 offices.', mins=1.5))
    for i, (img, cap) in enumerate([('fe/admissions.png', 'Admissions: steps, rounds, FAQ'), ('fe/calendar.png', 'Calendar: terms and exam weeks'), ('fe/contact.png', 'Contact: six offices')]):
        s.device(img, 96 + i * 588, y + 20, 552, cap)
    kit.note_bar(s, y + 440, 'FAQ uses the HTML details element, so it works without JavaScript and with a keyboard. This is progressive disclosure at no cost.', size=26)
    s.bullets(96, y + 560, 1728, [('Admissions.', '4 steps, 3 rounds with dates, requirements for 3 groups of applicants, 6 FAQ answers.'), ('Calendar.', '16 dates in 3 blocks: Semester 1, Semester 2 and Admissions 2027. It matches the exam news.'), ('Contact.', '6 offices with hours, email and phone, plus how to get to the campus.')], size=26, gap=14)

    # ------------------------------------------------------------------ login
    shot_slide(d, 'Screens', 'Login: one button per demo role, no hidden steps', 'Access', 'fe/login.png',
               [('Role first', 'The user picks who they are. The page after login depends on the role.'), ('Gate by role', 'A student who opens a staff address goes back to the student home.'),
                ('Sample data label', 'The demo says plainly that the data is made up.')],
               'Login page', N('Login is part of the demo. In production it moves to Keycloak. The role decides which shell loads.', mins=1))

    # ------------------------------------------------------------------ dashboard
    shot_slide(d, 'Screens', 'Student dashboard: what needs me, then what I can do', 'Student', 'fe/dashboard.png',
               [('Needs your attention', 'Only items that need action: a fee due, a document ready. Each has one link.'),
                ('Quick actions', 'Four tiles for frequent jobs. Full tile is the target.'),
                ('Six numbers', 'Balance, requests, next booking, next class, grade average, loans.'),
                ('Table below', 'My requests with a status pill. On a phone it turns into cards.')],
               'Dashboard, Tuesday 15 December', N('The dashboard answers three questions in order: what needs me, what can I do, how am I doing. The first answer is above the fold.', mins=1.5))

    # ------------------------------------------------------------------ assistant
    shot_slide(d, 'Screens', 'The assistant: answers that show their source', 'Student', 'fe/assistant.png',
               [('Cited answer', 'The reply names the rule and links to that handbook section.'), ('Quick questions', 'Chips below the chat teach what to ask, so nobody faces a blank box.'),
                ('Trace panel', 'Supervisor, Knowledge agent, section 8.1. The user can see how the answer was made.'), ('Slip upload', 'A payment slip goes to a person, not to the model.')],
               'Assistant page with one cited answer', N('This is the heart of the product. The student asks in words. The answer cites the rule. The panel shows the steps. Any change would ask for a yes first.', mins=2))

    # ------------------------------------------------------------------ popup
    shot_slide(d, 'Screens', 'The same assistant opens as a pop-up from any page', 'Student', 'fe/popup.png',
               [('No page change', 'The pop-up opens over the current page, so the student keeps their place.'), ('Real dialog', 'It has a title, traps focus and closes with Escape.'),
                ('Full page option', 'A link opens the full assistant page when the student wants more room.')],
               'Assistant pop-up over the dashboard', N('Context matters. A student looking at fees can ask about fees without leaving.', mins=1))

    # ------------------------------------------------------------------ studies + library
    s, y = new(d, 'Studies and library: tables that stay readable', 'Student', 'Screens', N(
        'Studies shows the timetable and grades with a trend chart. The library has a search box, field filters and paging. On a phone every table becomes a list of cards.', prove='Studies.tsx Trend chart, Library.tsx FIELDS and PAGE = 12.', mins=1.5))
    s.device('fe/studies.png', 96, y + 6, 840, 'Studies: timetable and grades')
    s.device('fe/library.png', 984, y + 6, 840, 'Library: loans, search and filters')
    kit.note_bar(s, y + 560, 'Library: 40 books, 5 field filters, 12 per page, a live count. Studies: average by semester with the 2.00 pass line drawn dashed.', size=24)

    # ------------------------------------------------------------------ fees requests bookings
    s, y = new(d, 'Fees, requests and bookings: every step has a visible state', 'Student', 'Screens', N(
        'Fees show what is owed and when. Requests show a timeline, Submitted, Under review, Ready, Collected. Bookings show confirmed rooms and can be added to the calendar.', prove='Status steps from the Status Timeline component.', mins=1.5))
    for i, (img, cap) in enumerate([('fe/fees.png', 'Fees'), ('fe/requests.png', 'My requests'), ('fe/bookings.png', 'My bookings')]):
        s.device(img, 96 + i * 588, y + 20, 552, cap)
    kit.note_bar(s, y + 440, 'Four states for every request: Submitted, Under review, Ready, Collected. Status is a pill with a word, never colour only.', size=26)
    s.bullets(96, y + 560, 1728, [('Fees.', 'The balance and the due date first, then the way to pay, then the slip upload.'), ('Requests.', 'Each request has a reference, a type, a date and a pill. The detail page shows the timeline.'), ('Bookings.', 'Upcoming and past rooms. A confirmed booking can be cancelled behind a dialog or added to a calendar.')], size=26, gap=14)

    # ------------------------------------------------------------------ booking new
    shot_slide(d, 'Screens', 'Booking a room: a short form with fixed choices', 'Student', 'fe/newbooking.png',
               [('Choices, not typing', 'Group size, then room, then a slot chip. The user cannot type an invalid time.'), ('Reason on every slot', 'A taken slot says why, and a small room says it is too small for the group.'),
                ('Calendar file', 'After booking the user can download an .ics file.')],
               'New booking', N('Bookings use one reservation engine. The form lets the user choose only valid slots.', mins=1))

    # ------------------------------------------------------------------ notifications handbook profile
    s, y = new(d, 'Notifications, handbook and profile: the quiet pages', 'Student', 'Screens', N(
        'Notifications open the page they talk about. The handbook has search and chapter filters. The profile links LINE and Telegram with a code.', prove='Notifications.tsx, Handbook.tsx, Profile.tsx.', mins=1.5))
    for i, (img, cap) in enumerate([('fe/notifications.png', 'Notifications open their page'), ('fe/handbook.png', 'Handbook: search and chapters'), ('fe/profile.png', 'Profile and channel codes')]):
        s.device(img, 96 + i * 588, y + 20, 552, cap)
    kit.note_bar(s, y + 440, 'Handbook has 21 sections and each answer from the assistant links to its section by an anchor.', size=26)
    s.bullets(96, y + 560, 1728, [('Notifications.', 'Each message opens the page it talks about, such as Fees or a request.'), ('Handbook.', 'Search box, chapter chips and a live count: "1 of 21 sections".'), ('Profile.', 'Account details and a one-time code that links LINE or Telegram.')], size=26, gap=14)

    # ------------------------------------------------------------------ staff
    s, y = new(d, 'Staff console: one queue for chats and requests', 'Staff', 'Screens', N(
        'Staff see one queue. Four counts at the top, a filter for chats or requests, and a side menu. When a student sends a payment slip, an alert appears. Every action leaves an audit record.', prove='StaffPages.tsx Queue, audit seeded with 14 records.', mins=2))
    for i, (img, cap) in enumerate([('fe/staff-queue.png', 'Queue with counts'), ('fe/staff-conversations.png', 'Conversations'), ('fe/staff-audit.png', 'Audit log')]):
        s.device(img, 96 + i * 588, y + 20, 552, cap)
    kit.note_bar(s, y + 440, 'While a staff member owns a chat, the assistant stops replying. Staff can then record a payment after a yes, and the audit log shows who did it.', size=26)
    s.bullets(96, y + 560, 1728, [('Queue.', 'Four counts (chats waiting, requests to review, ready to collect, in the queue) and a filter for All, Chats or Requests.'), ('Conversations.', 'Take over, reply by hand, release back to the assistant. A new chat raises an alert on every staff page.'), ('Audit log.', '14 records in the demo: who, what and when, for every change the assistant or a person made.')], size=26, gap=14)

    # ------------------------------------------------------------------ section build
    kit.section_slide(d, 6, 'How it is built', 'Responsive layout, speed, architecture and parts.', notes=N('Under the hood.', mins=0)).section = 'Build'

    # ------------------------------------------------------------------ responsive
    s, y = new(d, 'Responsive design: the phone layout is designed, not squeezed', 'Responsive', 'Build', N(
        'Most students will open this on a phone. On 390 pixels wide the stat cards go to two columns, tables turn into cards, and the menu opens as a panel. All controls have 44 pixel targets.', prove='Playwright tests run a phone-size page; the touch audit used 390 by 844.', mins=2))
    for i, (img, cap) in enumerate([('fe/m-dashboard.png', 'Dashboard'), ('fe/m-library.png', 'Library'), ('fe/m-menu.png', 'Menu')]):
        s.device(img, 96 + i * 340, y + 6, 310, cap)
    s.text(1140, y + 6, 684, 'WHAT CHANGES ON A PHONE', size=22, weight=700, color=C['teal'], tracking=2)
    s.bullets(1140, y + 50, 684, [
        'One column, with the heading at 32 px so it still fits',
        'Stat cards in two columns, smaller type',
        'Tables become cards with a label for each value',
        'Menu opens as a full panel, Escape closes it',
        'Assistant opens full height',
        'Every control is at least 44 px',
    ], size=24, gap=14)

    # ------------------------------------------------------------------ performance
    s, y = new(d, 'Speed: small first download, photos that do not shift the page', 'Performance', 'Build', N(
        'We split the code so each page loads when it is opened. Honestly, the saving is small, about 5 percent, because most weight is React, the router and the data library, not our pages. The photos are webp, 16 files and 2.1 megabytes in total, with set sizes and lazy loading.', prove='vite build output, 14 December 2026: before 132 KB gzip in one file, after about 126 KB gzip at first load and each page 0.4 to 2 KB.', mins=2))
    kit.big_number(s, 96, y + 6, 400, '126 KB', 'JavaScript at first load, gzip. Was 132 KB.', nsize=84)
    kit.big_number(s, 520, y + 6, 400, '19', 'chunks that load on demand', nsize=84)
    kit.big_number(s, 944, y + 6, 400, '8 KB', 'CSS, gzip', nsize=84)
    kit.big_number(s, 1368, y + 6, 456, '2.1 MB', 'for all 16 photos, webp', nsize=84)
    s.bullets(96, y + 290, 1728, [
        ('Route splitting.', 'Pages load with React.lazy and a Suspense fallback. A visitor to the home page does not download the staff pages.'),
        ('Photos.', 'Converted to webp at 1200 px and quality 72. Every image has width and height. Only the hero loads at once, the rest are lazy.'),
        ('Fonts.', 'Inter Variable as woff2. The browser takes only the Latin file it needs, 48 KB.'),
        ('Cache.', 'Hashed file names let the browser keep scripts. Photos have no hash, so a changed photo needs a new name.'),
        ('Honest limit.', 'We did not run a full Lighthouse audit. That is on the next-steps list.'),
    ], size=28, gap=22)

    # ------------------------------------------------------------------ architecture
    s, y = new(d, 'Frontend architecture: one app, three shells', 'Architecture', 'Build', N(
        'One React app. The router chooses a shell: public, student or staff. Each shell holds pages. Pages use shared parts from one file and get data through react-query from the REST API.', prove='App.tsx, components/, lib/.', mins=2))
    kit.chain(s, 96, y + 20, 1728, [('main.tsx', 'providers'), ('App.tsx', '38 routes, role gate'), ('Shell', 'public, student, staff'), ('Pages', '24 files'), ('ui.tsx', '22 shared parts')], gap=50, h=150, size=22, tsize=24)
    rows = [['Layer', 'Tool', 'Why this choice'],
            ['Build', 'Vite 7', 'Instant start, small output, code splitting'],
            ['UI', 'React 19 + TypeScript', 'Typed components, every prop checked at build time'],
            ['Style', 'Tailwind v4 + CSS tokens', 'Tokens from Figma, no stray values'],
            ['Routing', 'react-router', 'Nested layouts, role-gated routes'],
            ['Data', 'react-query', 'Cache, loading and error states for free'],
            ['Icons', 'Lucide', 'Same set as the Figma library']]
    s.table(96, y + 220, [260, 480, 988], rows, size=24, hsize=22, pad=13, minrow=56)

    # ------------------------------------------------------------------ components
    s, y = new(d, '22 shared parts make every page look like one product', 'Components', 'Build', N(
        'Pages do not style their own buttons or cards. They import them. That is why a change in one place reaches every page. In Figma the library has 73 components and 50 sets; the code keeps the ones the prototype needs.', prove='components/ui.tsx exports 22 names; Figma library v1.4.0.', mins=1.5))
    groups = [('Actions', ['Button, buttonClass', 'BackLink', 'FilterChips']),
              ('Containers', ['Card', 'StatCard', 'Dialog', 'Banner']),
              ('Data', ['ResponsiveTable', 'TableWrap, Th, Td', 'StatusPill']),
              ('Forms', ['TextField']),
              ('Feedback', ['Skeleton, LoadingBlock', 'ErrorState', 'EmptyState', 'DemoLabel']),
              ('Page', ['PageHeader'])]
    x, yy = 96, y + 6
    for i, (g, items) in enumerate(groups):
        cx = 96 + (i % 3) * 588
        cy = y + 6 + (i // 3) * 300
        s.rect(cx, cy, 552, 270, fill=C['bg'], stroke=C['border'], r=16)
        s.text(cx + 24, cy + 20, 500, g, size=30, weight=700, color=C['teal'])
        s.bullets(cx + 24, cy + 72, 500, items, size=24, gap=10)
    kit.note_bar(s, y + 640, 'Also shared: Chat (message list, bubbles), RequestView, AppShell, StaffShell, Public parts, AssistantPopup.', size=24)

    # ------------------------------------------------------------------ section quality
    kit.section_slide(d, 7, 'Quality and next steps', 'What we tested, what we fixed, and what is left.', notes=N('Evidence.', mins=0)).section = 'Quality'

    # ------------------------------------------------------------------ tests
    s, y = new(d, 'Four layers of tests, all green', 'Evidence', 'Quality', N(
        'Each layer catches a different kind of mistake. Backend tests cover rules. Component tests cover the shared parts. Browser tests walk real journeys on a phone and a laptop. The scanner covers accessibility.', prove='pytest 141 passed, vitest 5, Playwright 31, axe 33 pages, tsc clean, oxlint 0 errors, run 14 December 2026.', mins=1.5))
    kit.big_number(s, 96, y + 6, 400, '141', 'backend tests (pytest)', nsize=110)
    kit.big_number(s, 520, y + 6, 400, '5', 'component tests (Vitest)', nsize=110)
    kit.big_number(s, 944, y + 6, 400, '31', 'browser journeys (Playwright)', nsize=110)
    kit.big_number(s, 1368, y + 6, 456, '33', 'pages scanned twice by axe', nsize=110)
    s.bullets(96, y + 330, 1728, [
        ('Browser tests.', 'Book a room and cancel it, renew a book, hand a chat to staff, record a payment, filter the library, search the handbook, download a calendar file.'),
        ('Own data.', 'The tests start their own server and an empty database. They never touch the demo data.'),
        ('Static checks.', 'TypeScript has no errors. The linter reports no errors, only a few fast-refresh warnings.'),
    ], size=26, gap=16)

    # ------------------------------------------------------------------ what we changed
    s, y = new(d, 'We audited our own work against the theory, then fixed it', 'Applied this week', 'Quality', N(
        'This is the honest part. We compared the finished frontend with the theory. Where it did not match, we changed it. The biggest finding was touch targets: almost everything was under 44 pixels on a phone.', prove='Commits bd28321 and f25528f, plus the touch-target and lazy-loading change of 14 December.', mins=2))
    rows = [['Finding', 'Theory', 'Change'],
            ['241 of 256 touch targets under 44 px', "Fitts's law, WCAG 2.5", '44 px minimum on touch screens for buttons, fields, icons, menu links'],
            ['One 132 KB script for every page', 'Doherty, performance budget', 'Route splitting, 19 chunks'],
            ['No handbook search, long library table', "Hick's law", 'Search, chapter chips, field filters, paging'],
            ['Tall stacked dashboard on a phone', "Miller's law, chunking", '"Needs your attention", quick actions, two-column cards'],
            ['No page titles, no skip link', 'WCAG 2.4, Nielsen 1', 'Titles per route, skip link, scroll to top'],
            ['Grades were only numbers', 'Visibility, recognition', 'Average-by-semester chart with the pass line'],
            ['Booking not in the phone calendar', "Jakob's law", 'Download as .ics file'],
            ['Gaps for guests', 'Nielsen 10, task coverage', 'Admissions, calendar and contact pages']]
    s.table(96, y - 4, [620, 420, 688], rows, size=24, hsize=22, pad=14, minrow=76)

    # ------------------------------------------------------------------ usability plan
    s, y = new(d, 'Usability testing: three new people, five tasks, two measures', 'Plan', 'Quality', N(
        'We have a test sheet and a script. Teammates will run it with three people who have never seen the system. We have not collected results yet and we do not show any here. We will report the System Usability Scale score and the task success rate.', prove='docs/working/usability-test-sheet.md. Nielsen and Landauer 1993: L = 0.31 problems found per user.', mins=2))
    s.rect(96, y + 6, 840, 300, fill=C['teal_tint'], stroke=C['teal_200'], r=16)
    s.text(124, y + 26, 780, 'System Usability Scale', size=28, weight=700, color=C['teal'])
    s.text(124, y + 76, 780, 'SUS = 2.5 × ( Σ (odd item − 1) + Σ (5 − even item) )', size=26, weight=700, color=C['ink'], lh=1.3)
    s.text(124, y + 150, 780, '10 questions, answers 1 to 5. Score 0 to 100. Average systems score about 68. Our target is 68 or more.', size=24, color=C['text'], lh=1.3)
    s.rect(984, y + 6, 840, 300, fill=C['bg'], stroke=C['border'], r=16)
    s.text(1012, y + 26, 780, 'How many users are enough', size=28, weight=700, color=C['teal'])
    s.text(1012, y + 76, 780, 'Found = 1 − (1 − 0.31)^n', size=26, weight=700, color=C['ink'], lh=1.3)
    s.text(1012, y + 130, 780, '3 users find about 67 percent of problems.\n5 users find about 84 percent.', size=24, color=C['text'], lh=1.4)
    s.text(96, y + 340, 1728, 'THE FIVE TASKS (NAMES OF PAGES ARE NEVER GIVEN)', size=22, weight=700, color=C['teal'], tracking=2)
    s.bullets(96, y + 384, 1728, ['Book a study room for four people on Thursday afternoon', 'Find how much tuition is still owed and when it is due', 'Ask for two official transcripts and check the state', 'Renew the book Clean Architecture', 'Find the rule about a missed exam and say its section number'], size=28, gap=14)

    # ------------------------------------------------------------------ limits
    s, y = new(d, 'What we did not do, and what we know is weak', 'Honest limits', 'Quality', N(
        'We list these ourselves so nobody has to find them. The biggest is that no outsider has tested the interface yet.', mins=1.5))
    s.bullets(96, y + 10, 1728, [
        ('No usability results yet.', 'The plan is ready, the tests are next. The laws on the earlier slides are design input, not proof that users succeed.'),
        ('Administrator view, Keycloak, Thai language.', 'Planned for Project II.'),
        ('A scanner is not a screen reader.', 'Axe found 0 violations, but we have not yet watched a screen reader user work through a journey.'),
        ('Some secondary text is 12 px.', 'Notes and table headers use the 12 px style. It passes contrast but is small for some readers.'),
        ('No full Lighthouse run.', 'Our speed numbers are bundle sizes and a server timing, not field data.'),
        ('Loading fallback is plain text.', 'When a page chunk loads, the user sees the word "Loading", not a layout skeleton.'),
    ], size=30, gap=30)

    # ------------------------------------------------------------------ next steps
    s, y = new(d, 'Next steps after the presentation', 'Plan', 'Quality', N(
        'Short list, in order.', mins=1))
    rows = [['Step', 'What', 'Measure of done'],
            ['1', 'Run the usability test with three new people', 'Task success rate and SUS score written down'],
            ['2', 'Fix every problem two or more users had', 'Retest the same tasks'],
            ['3', 'Screen reader pass (VoiceOver) on three journeys', 'No blocked task'],
            ['4', 'Lighthouse run on home, dashboard and assistant', 'Performance 90 or more on a mid phone'],
            ['5', 'Layout skeleton for the page loading fallback', 'No jump when a page chunk arrives'],
            ['6', 'Thai language and the administrator view', 'Project II plan']]
    s.table(96, y + 6, [120, 920, 688], rows, size=28, hsize=22, pad=16, minrow=92, first_bold=False)

    # ------------------------------------------------------------------ summary
    s, y = new(d, 'Summary: the interface follows the theory and we can show where', 'Summary', 'Quality', N(
        'Three takeaways. One, the main feature is an agent that acts: 22 tools, a strict yes, one transaction and an audit record. Two, every theory has a place in the product and a number or a screen as proof. Three, we audited ourselves and fixed what did not match.', mins=1.5))
    kit.big_number(s, 96, y + 6, 550, '22', 'agent tools, 7 can write, each behind a yes', nsize=110)
    kit.big_number(s, 686, y + 6, 550, '8', 'laws applied and shown', nsize=110)
    kit.big_number(s, 1276, y + 6, 548, '0', 'accessibility violations found', nsize=110)
    s.bullets(96, y + 330, 1728, [
        ('One agent, one product.', 'It cites, looks up and acts. 22 shared parts, 24 pages, 38 routes, light and dark.'),
        ('Measured.', 'Contrast by formula, touch targets by audit, speed by build output.'),
        ('Honest.', 'Usability results come next, and we say what is weak.'),
    ], size=30, gap=18)

    # ------------------------------------------------------------------ questions
    s = d.add(kind='dark', bg='#0B3D39', footer=False, number=True, notes=N('Questions. Keep the demo ready: dashboard, assistant, library, staff queue.', mins=0))
    s.rect(96, 340, 160, 14, fill=C['lime'])
    s.text(96, 380, 1500, 'Questions', size=120, weight=700, color='#FFFFFF', lh=1.05)
    s.text(96, 560, 1500, 'Live demo ready: dashboard, assistant, library, staff queue.', size=40, color='#CFE8E4', lh=1.3)
    s.text(96, 640, 1500, 'Source: github.com/SaiWaiYanLynn/smart-university-website', size=30, color='#99F6E4')

    return d
