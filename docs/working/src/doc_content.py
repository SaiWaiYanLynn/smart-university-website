"""Content of the project documentation. Edit the text here, then run build_project_documentation.py."""
import ast
import os

from doc_core import h1, h2, h3, p, ul, ol, quote, pb, code, table, img, grid, refs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))

# ---------------------------------------------------------------- facts that feed the text
_tree = ast.parse(open(os.path.join(HERE, 'build_feasibility_v3.py')).read())
SURVEY = next(ast.literal_eval(n.value) for n in _tree.body
              if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'SURVEY')
TOT = [sum(1 for r in SURVEY if r[1][i] == 'Y') for i in range(7)]
PART = [sum(1 for r in SURVEY if r[1][i] == 'P') for i in range(7)]
assert len(SURVEY) == 17 and TOT == [13, 3, 11, 15, 0, 0, 0] and PART == [2, 1, 0, 1, 0, 3, 1], (TOT, PART)

REFS = [
    ('peyton', 'Peyton, K., Unnikrishnan, S., & Mulligan, B. (2025). A review of university chatbots for student support: FAQs and beyond. Discover Education, 4. https://doi.org/10.1007/s44217-025-00397-7'),
    ('nnbot', 'Rattanapoka, C., et al. (2020). Educational response and notification system using LINE Bot. Journal of Information Science and Technology, 10(2), 59-70. https://doi.org/10.14456/jist.2020.19'),
    ('ijece', 'Rukhiran, M., & Netinant, P. (2022). Automated information retrieval and services of graduate school using chatbot system. International Journal of Electrical and Computer Engineering, 12(5), 5330-5338. https://doi.org/10.11591/ijece.v12i5.pp5330-5338'),
    ('buriram', 'Faiprom, C. (2024). The development of chatbot application for student services: A case study of Buriram Rajabhat University. The Journal of Spatial Innovation Development, 5(3), 45-65. https://doi.org/10.14456/jsid.2024.20'),
    ('rag', 'Lewis, P., Perez, E., Piktus, A., et al. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. Advances in Neural Information Processing Systems, 33. https://arxiv.org/abs/2005.11401'),
    ('react', 'Yao, S., Zhao, J., Yu, D., et al. (2023). ReAct: Synergizing reasoning and acting in language models. International Conference on Learning Representations (ICLR 2023). https://arxiv.org/abs/2210.03629'),
    ('wcag', 'World Wide Web Consortium (2023). Web Content Accessibility Guidelines (WCAG) 2.2. https://www.w3.org/TR/WCAG22/'),
    ('oidc', 'Sakimura, N., Bradley, J., Jones, M., de Medeiros, B., & Mortimore, C. (2014). OpenID Connect Core 1.0. OpenID Foundation. https://openid.net/specs/openid-connect-core-1_0.html'),
    ('langchain', 'LangChain documentation. Agents, tools and multi-agent patterns. https://docs.langchain.com'),
    ('fastapi', 'FastAPI documentation. https://fastapi.tiangolo.com'),
    ('postgres', 'PostgreSQL 16 documentation. https://www.postgresql.org/docs/16/'),
    ('pgvector', 'pgvector: open-source vector similarity search for PostgreSQL. https://github.com/pgvector/pgvector'),
    ('keycloak', 'Keycloak documentation. https://www.keycloak.org/documentation'),
    ('chatwoot', 'Chatwoot documentation. https://www.chatwoot.com/docs'),
    ('openrouter', 'OpenRouter documentation. https://openrouter.ai/docs'),
    ('line', 'LINE Messaging API documentation. LY Corporation. https://developers.line.biz/en/docs/messaging-api/'),
    ('telegram', 'Telegram Bot API. https://core.telegram.org/bots/api'),
    ('react_lib', 'React documentation. https://react.dev'),
    ('vite', 'Vite documentation. https://vite.dev'),
    ('docker', 'Docker Compose documentation. https://docs.docker.com/compose/'),
    ('figma', 'Figma Help Center, prototyping and variables. https://help.figma.com'),
    ('lucide', 'Lucide icon library. https://lucide.dev'),
    ('mermaid', 'Mermaid diagramming and charting tool. https://mermaid.js.org'),
    ('drawio', 'draw.io (diagrams.net). https://www.drawio.com'),
]
R = {k: f'[{i + 1}]' for i, (k, _) in enumerate(REFS)}

# ================================================================ 1
h1('1. Abstract')
p('Universities have put many services online, but a student still has to move between separate systems, search long PDF handbooks '
  'and ask staff for the state of a request. This project designs the Smart University Website, a student services assistant for a university. '
  'A student, instructor, staff member or administrator writes in a web chat, on LINE or on Telegram. '
  'The assistant answers from the rules of the university and names the section it used. '
  'It completes bookings and requests after the user says yes, writes an audit record for every change, and hands the chat to a person when it is not sure.')
p('We first surveyed 17 university websites, 12 in Thailand and 5 abroad, on seven capabilities. '
  f'Basic services are common: {TOT[0]} of 17 take a request online and {TOT[3]} of 17 offer an assistant or an official chat channel. '
  'No website had an assistant that answers from its own rules, completes a request in the chat, or reaches all services from one place. '
  'We then ran a feasibility study, wrote 33 functional and 5 non-functional requirements, and designed the system. '
  'One supervisor agent routes each message to one of four specialist agents. A role middleware gives each role its own tools. '
  'The design is shown in 12 diagrams, including a data model of 44 entities, and in a clickable Figma prototype of 270 frames in 12 stories.')
p('At the time of writing, the project is at the end of its design phase. The code is planned for the build phase, so this document reports design results and the results of one technical test. '
  'It does not report model accuracy or response times. These are planned measurements, and their targets are proposals.')
p('Keywords: university services, conversational assistant, retrieval-augmented generation, multi-agent system, LINE, Telegram, requirements engineering, prototype.')

# ================================================================ 2
h1('2. Introduction')
h2('2.1 Background and motivation')
p('A university student deals with many offices. A transcript comes from the registrar, a study room from the library or the faculty, and a fee receipt from the finance office. '
  'Each service has its own address and often its own login. Rules about absences, grades or fees sit inside handbooks in PDF format. '
  'Staff answer the same questions every day, and a case that one staff member handles is often visible only in that person\'s inbox.')
p('Students already use chat apps all day. In Thailand, LINE is the main channel, and Telegram is common among younger users. '
  'Fifteen of the 17 universities that we checked already run an assistant or an official chat channel. '
  'The channel exists, but at most universities it only answers questions or sends notices. It does not connect the services.')
h2('2.2 Problem statement')
p('Our own survey, described in section 4.3 and in Appendix A, shows that the problem is not a missing service. The problem is that services are split apart, one way, and out of reach of a conversation. '
  'Three problems follow.')
table('The three problems and the evidence for each', ['Problem', 'What a student meets', 'Evidence from the survey'], [
    ['Services are split across separate systems', 'A transcript, a room and a library book mean three systems with three logins. The student must know which system does which job.', f'{TOT[0]} of 17 universities offer an online request, but in a separate registrar system. 0 of 17 reach all services from one place.'],
    ['Information is published but hard to find', 'The rule is inside a PDF handbook, and site search matches page titles, not the rule inside the file. Many students ask a senior instead.', '0 of 17 have an assistant that answers from the university\'s own regulations and shows the rule.'],
    ['Case records exist but are hard to share', 'A case sits in one staff inbox. If that person is away, the student explains everything again and cannot see the state of the request.', f'Only {TOT[1]} of 17 show the state of a request. None of the 12 Thai universities does.'],
], [24, 42, 34])
h2('2.3 Objectives')
p('The project has seven objectives. Each one can be checked at the end of the build.')
ol(['Index the regulation documents and answer at least 80 percent of a 50-question test set correctly, with a source citation on every answer.',
    'Move the common tasks of a student into one conversation: ask a policy question, read the own record, book an advisor appointment or a study room, search the library catalogue, renew a loan, and submit and track a request.',
    'Give every booking and every request a durable state and a visible history, and tell the student when the state changes.',
    'Keep the context of a conversation across staff changes, channels and days, so that a student never restates a case. A staff member who takes over reads a summary and a draft reply.',
    'Let staff, instructors and administrators do routine work by asking the same assistant. The linked account sets the role, the role sets the tools, and every write asks for a yes and leaves an audit record.',
    'Keep every component free to use and every hosted component open source. The language model runs on the free tier of OpenRouter, so the build budget is zero.',
    'Show that the system makes a task easier by comparing the steps and the time a student needs to submit one request and check its state, before and after.'])
h2('2.4 Scope')
p('The system is built as a reference implementation that a university can adopt. The backend, the agent layer, the interfaces and the data model are the product. '
  'An adopting university supplies its own documents, student data, identity provider and channel accounts. '
  'For the studies in this project, the target institution is a fictional university, Thales University, and all data is made up.')
table('Scope of Project I', ['In scope for Project I', 'Out of scope, or deferred to Project II'], [[
    'Public website, student portal and role consoles in one React application. Keycloak login with four roles. One supervisor and four agents. Chat for staff, instructors and administrators, limited by role. Human handoff. Three channels with one history. Library search and loan renewal. Payment slip check by staff. Extended features such as memory, reminders, attendance and advising. An evaluation set of 50 questions and 100 routing messages. Docker Compose that starts everything.',
    'Payment processing. Library borrowing, returning and holds. Event registration and maintenance reports. Course add and drop. Bookable resources other than advisor appointments and study rooms. Channels beyond web, LINE and Telegram. Mobile apps, voice, and languages beyond English and Thai. Model training. Integration with a real student information system.']], [50, 50], small=True)
h2('2.5 Terms used in this document')
table('Terms used in this document', ['Term', 'Meaning'], [
    ['Assistant', 'The chat service that answers questions and completes tasks for a user.'],
    ['Agent', 'A program that uses a language model to choose a tool and read the result. Our system has one supervisor and four specialist agents.'],
    ['Supervisor', 'The agent that reads the message and the role, splits the message into tasks and calls the right specialist agent.'],
    ['Tool', 'A function that an agent can call, for example "list free slots" or "read own balance".'],
    ['Retrieval-augmented generation (RAG)', 'A method in which the system first finds passages in a set of documents and the model then answers from those passages.'],
    ['Role middleware', 'A layer that removes the tools that a role cannot use, before the model sees the list of tools.'],
    ['Audit record', 'A stored entry that says who did what, to which item and when.'],
    ['Handoff', 'The step in which a chat passes from the assistant to a staff member. While a staff member owns the chat, the assistant stays silent.'],
    ['OIDC (OpenID Connect)', 'A standard for login. The login service issues a signed token that the application checks.'],
    ['Keycloak', 'The open-source login service that signs every user in and holds the role.'],
    ['Chatwoot', 'The open-source service that connects the web chat, LINE and Telegram and supports human handoff.'],
    ['OpenRouter', 'A service that gives one interface to many hosted language models, some of them free.'],
    ['Webhook', 'A web address that one service calls to pass a message to another service.'],
    ['Prototype', 'A clickable Figma file that shows the screens and the chats. It has no working backend.'],
], [26, 74], small=True)
h2('2.6 Structure of this document')
p('Section 3 reviews related work. Section 4 describes the methods: the survey and the feasibility study, requirements engineering, design and diagrams, and prototyping. '
  'Section 5 gives the results and section 6 discusses them. Section 7 concludes. Section 8 lists the references. The appendices hold the full survey table, the full requirement list, use cases, diagram source code and prototype screenshots.')
img('channels_and_roles.png', 16.5, 'How people reach the system. Users write on LINE, Telegram or the web chat. Chatwoot passes the message to the agentic backend, and Keycloak supplies the role.')

# ================================================================ 3
h1('3. Literature')
p('This section reviews published work on university chatbots, the Thai LINE chatbots that are closest to our idea, and the two technical ideas that our design uses: retrieval-augmented generation and tool-using agents.')
h2('3.1 Chatbots for student support')
p(f'Peyton, Unnikrishnan and Mulligan {R["peyton"]} reviewed chatbots that handle student questions outside the classroom. Their review compares eight university implementations and covers both language-processing and generative approaches. '
  'They report that closed-domain data sets are still hard to collect and curate, and that universities use chatbots less than other sectors do. '
  'They suggest using the data that universities already hold, together with newer generative models. This matches our design, which starts from the published documents of the university.')
h2('3.2 LINE chatbots in Thai universities')
p('LINE is the main chat app in Thailand, so Thai universities have built several LINE chatbots. We reviewed three published studies.')
table('Published LINE chatbots at Thai universities', ['Study', 'Service', 'Technology', 'Result or limit'], [
    [f'Rattanapoka et al., 2020 {R["nnbot"]}', 'NN Bot at KMUTNB. Educational information and notices. The information was scattered over many websites.', 'LINE app with Dialogflow for language processing.', 'Answers and notices from defined intents. We found no evaluation figures in the sources that we read.'],
    [f'Rukhiran and Netinant, 2022 {R["ijece"]}', 'A graduate school service. Programs, news, student information and a link to an online application.', 'Dialogflow intents connected to the LINE Messaging API.', 'Gives information around the clock. The authors plan to connect it to the university server.'],
    [f'Faiprom, 2024 {R["buriram"]}', 'Student services at Buriram Rajabhat University in 8 areas, such as enrolment, tuition payment, grade appeals and calendars.', 'LINE Bot Designer, Dialogflow, PHP and Laravel. A web app lets staff edit the answers.', '385 students rated satisfaction as high (mean 4.42, standard deviation 0.65). Covers only the intents that were written in advance.'],
], [20, 30, 24, 26], small=True)
p('All three systems follow the same pattern. A developer writes intents and replies in advance, and the system matches each message to one of them. '
  'This works well for frequent questions, and it can be reliable. The limit is coverage. A question outside the list reaches a fallback reply, and a new service needs a new hand-built flow. '
  'None of the three answers from the regulation documents of the university and shows the rule, and none completes a request and reports its state in the same chat.')
h2('3.3 Retrieval-augmented generation')
p(f'A language model alone can write a fluent answer that is wrong. Lewis et al. {R["rag"]} proposed retrieval-augmented generation (RAG). '
  'The model is combined with a search over a set of documents, so that the answer is built from retrieved passages and not only from what the model learned in training. '
  'For a university, the documents are the handbooks, the regulations and the fee announcements. '
  'In our design the Knowledge agent answers a policy question only from retrieved passages. If no passage scores above a threshold, the agent refuses and offers a person. Every answer carries the source title and section.')
h2('3.4 Tool-using agents')
p(f'Yao et al. {R["react"]} showed that a model can alternate between reasoning steps and actions, such as a lookup, and use the results of the actions to answer. '
  'This is the basis of the tool-using agents that current frameworks support. In our design, the agents act through a fixed set of tools. '
  'A tool takes the identity of the user from the checked login token and never from the text of the message, and every write asks for a yes. '
  'The supervisor pattern follows the documentation of LangChain, in which one agent calls specialist agents as tools '
  f'{R["langchain"]}.')
h2('3.5 The gap')
p('Together, the literature and our survey point to one gap. Existing university assistants answer from scripted intents, and they work inside one service. '
  'We did not find a published system that combines retrieval from the own regulations of a university, several services, action through tools, source citation and state tracking in one assistant for every role. '
  'We do not claim that nobody has built conversational university services. Our claim is about the kind of system. Whether the new kind works better is a question that the build phase must answer with measurements.')

# ================================================================ 4
h1('4. Methodologies')
h2('4.1 Overview of the method')
p('We worked in the order that a software project normally follows: understand the problem, check that it can be solved, state the requirements, design, and then show the design in a prototype. '
  'Each step produced a document that the next step used.')
table('Method steps and their outputs', ['Step', 'What we did', 'Output'], [
    ['1. Problem evidence', 'Surveyed 17 university websites on seven capabilities. Reviewed published research on university chatbots.', 'Survey report. Section 3.'],
    ['2. Feasibility', 'Judged the project on technical, operational, resource, time and data feasibility. Listed the risks.', 'Feasibility report, version 3.'],
    ['3. Requirements', 'Named the stakeholders. Wrote user stories, use cases, functional and non-functional requirements. Fixed the scope.', '33 functional and 5 non-functional requirements. Use cases.'],
    ['4. Design', 'Designed the architecture, the agents, the data model, the state machines, the security rules and the deployment.', '12 diagrams.'],
    ['5. Technical test', 'Tested Chatwoot with real LINE and Telegram accounts for one day.', '11 checks, 9 passed.'],
    ['6. Prototype', 'Built a clickable Figma prototype with a design system. Audited the links and the styles.', '270 frames in 12 stories.'],
], [18, 52, 30], small=True)

h2('4.2 Feasibility study')
p('The feasibility study used four dimensions: technical, operational and resource, time, and data with risk. It is in full in the feasibility report, version 3. This section gives its method and its main findings.')
h3('4.2.1 Technical feasibility')
p('We chose tools that are free or open source and that are well documented. The stack is Python 3.12 with FastAPI, LangChain and LangGraph for the agents, '
  'PostgreSQL 16 with pgvector for records and document vectors, Keycloak for login, self-hosted Chatwoot for the channels, React with Vite for the application, '
  'and Docker Compose with an ngrok tunnel for deployment. The language model runs on the free tier of OpenRouter, behind one adapter file.')
p('The code that we write is two processes, an API and a worker, built from one code base. We use no message broker of our own, no microservices and no Kubernetes. '
  'Two engines cover every feature. One reservation engine with slot locking handles anything that can be booked. One request state machine with four states handles anything that can be tracked. Each engine is written once.')
p('The biggest technical unknown is the free model tier. OpenRouter limits free models to 20 requests a minute. It also limits them to 50 requests a day for an account that has bought fewer than 10 credits, and to 1,000 requests a day above that. '
  f'These limits belong to the account, not to a key {R["openrouter"]}. One assistant turn uses several model calls, because the supervisor and each agent that it uses all call the model. '
  'We handle this with three measures: cached evaluation runs, an optional one-time purchase of 10 credits, and one adapter file so that a change of model touches no agent.')
h3('4.2.2 Operational and resource feasibility')
p('Students already use chat apps, so they need no training. The adoption risk is with staff, because an assistant takes over questions that they answer today. '
  'The design answers this. The assistant never decides on a payment, a request or a booking for a person, every write asks for a yes, and the assistant passes the chat to a person when it is unsure. '
  'The build budget is zero. The team plans four tracks by layer: infrastructure and identity, the document corpus and measurement, the agents and tools, and the React application with the channels. '
  'The owners of the tracks are not assigned yet.')
h3('4.2.3 Time feasibility')
p('The build runs for ten weeks. Two weeks add no new features: week 2 is for measuring, and week 10 is a buffer. The core requirements come first, and the extended ones start after the core passes its tests.')
table('The ten-week plan', ['Weeks', 'Phase', 'Work', 'Done when'], [
    ['1 to 2', 'Foundations', 'Compose stack, schema, Keycloak realm, model adapter, four agreed interfaces. Test set written. Free models compared before any agent code.', 'A user signs in, and the model is chosen on measured evidence.'],
    ['3 to 5', 'Core', 'Corpus indexed. Four agents, the supervisor, the role middleware, the audit writer. Slot locking. Four-state requests. Library search and renewal. Memory.', 'The core journey works end to end. The booking test shows no double booking.'],
    ['6 to 8', 'Channels and roles', 'Chatwoot with Telegram, then LINE. Handoff with summary and draft. Three role consoles. Payment record. Reminders and retries.', 'One conversation runs across three channels. Each role completes its main task by chat.'],
    ['9', 'Extended features and measurement', 'Attendance, advising, bulk reminders, account jobs, document upload, guest application. Access tests, load test, scoring, usability test with five students.', 'Every target is measured and every requirement has a test result.'],
    ['10', 'Buffer', 'No new features. Fix, document and rehearse.', 'We have room to fall behind without cutting a core feature.'],
], [10, 18, 44, 28], small=True)
p('If the team falls behind, the proposed cut order is: study plans and advisee signals, then bulk reminders and account creation from a file, then LINE. The core requirements are never cut. The team has not confirmed this order yet.')
h3('4.2.4 Data feasibility and privacy')
p('We use no real university data. We have no partner university, and real student records raise a privacy problem that a student team cannot handle. '
  'The regulation documents are written from public handbooks, in aligned English and Thai versions. Student records, charges, loans and bookable resources are generated with made-up names and numbers. '
  'The evaluation sets are 50 graded questions and 100 labelled routing messages, frozen before the agents are built, so that every test run can be repeated.')
h3('4.2.5 Risks')
table('Main risks and how the plan answers them', ['ID', 'Risk', 'Likelihood and impact', 'What we do'], [
    ['R1', 'The free model tier rate-limits us, a free model is withdrawn, or free models call tools unreliably.', 'High, medium', 'Test two or three free models in week 2 before any agent code. One adapter file. Cached evaluation runs. Decide about 10 credits before the evaluation. When the model is limited, say so and offer a person within 10 seconds.'],
    ['R2', 'Prompt injection, or a request for the data of another user.', 'Medium, high', 'Tools take the subject from the token, never from text. Each role has its own tool list. Every write needs a yes. A test suite attacks every tool.'],
    ['R3', 'Scope creep.', 'High, high', 'The scope list is frozen. Adding an item means removing one of the same size.'],
    ['R4', 'Four parallel tracks do not fit together, or the network blocks the tunnel.', 'Medium, high', 'Four interfaces agreed in week 1. Each track builds against a fake of the others. Test the network in week 2. A phone hotspot is the backup.'],
    ['R5', 'The schedule slips or the work is uneven.', 'Medium, high', 'A weekly milestone with a yes or no condition. Week 10 adds no feature. The cut order is fixed in advance.'],
    ['R6', 'Thai answers are weaker than English answers, or the agent sounds sure when the documents do not support it.', 'Medium, medium', 'Thai questions are in the test set from week 2. If no source scores above the threshold, the agent refuses.'],
    ['R7', 'LINE push messages exceed the quota of the free plan.', 'Medium, low', 'The demo traffic is small. The team decides whether the backend replies on LINE directly, which is free. Telegram has no such quota.'],
    ['R8', 'The scope is too large for ten weeks.', 'High, high', 'The core is built and tested first. Each extended feature reuses an existing agent. The team cuts at the first missed milestone.'],
], [6, 34, 14, 46], small=True)
h3('4.2.6 Recommendation')
p('The study recommended to proceed with adjustments. The code is one API and one worker, the supporting services are common, and the build budget is zero. '
  'Four adjustments keep the plan honest. We choose the model by testing it in week 2. We build the core before any extended feature. We fix the cut order in advance. We support English and Thai only, and we measure Thai from the start.')

h2('4.3 Requirements engineering')
h3('4.3.1 Elicitation')
p('We had no client and no access to real users, so we elicited requirements from three sources. The first is the survey of 17 websites, which shows what students can and cannot do today. '
  'The second is the published research in section 3. The third is the member knowledge of the team about student life, and the assignment brief. '
  'We did not run a student survey, because the team has no way to reach a sample large enough to mean anything. The website survey replaces it. This is a limit, and section 6.5 discusses it.')
h3('4.3.2 The survey')
p('On 5 and 6 October 2026 we checked the public pages of 17 universities, 12 in Thailand and 5 abroad. We used no logins. We asked the same seven questions of each university. '
  'A capability counted only when we found clear public evidence. A cross means that the capability is not offered to students, or that we found no public evidence after a targeted search of the own sites of that university.')
table('The seven capability questions', ['Code', 'Question'], [
    ['C1', 'Can a student submit a service request online through a real form?'],
    ['C2', 'After submitting, can the student see the state of the request without contacting staff?'],
    ['C3', 'Can a student book a room or a space online?'],
    ['C4', 'Is there an assistant or an official chat channel for student services?'],
    ['C5', 'Does that assistant answer from the university\'s own regulation documents and show which rule it used?'],
    ['C6', 'Can that assistant complete a request or a booking inside the conversation and then report its state?'],
    ['C7', 'Are these services reachable from one place, not from several separate systems?'],
], [10, 90], small=True)
h3('4.3.3 Stakeholders')
table('Stakeholders', ['Class', 'Stakeholder', 'Interest and influence'], [
    ['Primary users', 'Enrolled students. Student services staff.', 'Students want a correct answer and a finished task without a visit to a counter. Staff want fewer repeat questions and a full history of each case. Influence is high, because the system has no value if either group stays away.'],
    ['Secondary users', 'Instructors who act as advisors. Facility and library staff. The head of student services.', 'They want one booking per published slot and a view of their own classes, advisees and attendance. The head of the office wants volume and turnaround data. Influence is medium.'],
    ['Administrators', 'The IT administrator.', 'Manages accounts, roles, documents and deployment. Influence is high.'],
    ['Platform', 'The IT team.', 'Runs Chatwoot and sets up the channels. The IT team signs in to Chatwoot with its own login and is not a role in the application.'],
    ['External actors', 'OpenRouter. The LINE and Telegram interfaces. Guests and applicants.', 'The model service generates every reply, so it is a single point of failure. A guest reads the public site and never uses the assistant.'],
], [16, 30, 54], small=True)
h3('4.3.4 User stories and use cases')
p('We wrote ten user stories, two for each main role. Three examples follow.')
ul(['As a student, I want to ask about a regulation in chat and receive the answer with the rule it came from, so that I do not search PDF handbooks or rely on what a senior told me.',
    'As a staff member, I want to take over a conversation and see everything that the student already explained, so that a student whose case I inherit does not start again.',
    'As an instructor, I want to ask who missed a class and then ask the assistant to message those students after I say yes, so that a warning goes out the same day.'])
p('Two use cases are described in full. UC-01 reserves a bookable resource, and UC-02 records a payment after a slip. Appendix C has the steps and the alternative flows of both. '
  'The use case diagram (Figure 4.6) shows six actors and their use cases. Every use case that involves the assistant includes three rules: check the role and the rows, cite the source for a policy answer, and ask for a yes and write an audit record for every write.')
h3('4.3.5 Functional requirements')
p('We wrote 33 functional requirements. FR-01 to FR-19 are the core. FR-20 to FR-33 are extended features that build on the core. Each requirement is one sentence that a test can check. Appendix B has the full list.')
table('Functional requirements by group', ['Group', 'Requirements', 'Topic'], [
    ['Identity and roles', 'FR-01, FR-02, FR-19', 'Sign in through Keycloak. One role per account. Each role has its own tools.'],
    ['Knowledge', 'FR-04, FR-05, FR-06', 'Answer only from retrieved passages with a source. Refuse when no source fits. English and Thai.'],
    ['Records and library', 'FR-07, FR-16, FR-17', 'Own timetable, fees, loans. Catalogue search. Loan renewal.'],
    ['Booking', 'FR-08, FR-09, FR-10', 'List free slots. Reserve in one transaction. Cancel or move before the cut-off.'],
    ['Requests and payment', 'FR-11, FR-12, FR-18', 'Four request states. Tell the student on the original channel. Payment slip flow.'],
    ['Channels and handoff', 'FR-13, FR-14, FR-23', 'Handoff to staff. Web, LINE and Telegram with one history. Summary and draft for staff.'],
    ['Safety', 'FR-03, FR-15, FR-33', 'Store the route. Ask for a yes before every write and write an audit record. Record every reply.'],
    ['Memory and background work', 'FR-20, FR-21, FR-22, FR-25, FR-26', 'Memory across days. Reminders and watches. Retry of a failed question. Document upload. Request files.'],
    ['Role features', 'FR-27, FR-28, FR-29, FR-30, FR-31', 'Attendance and absence warnings. Advising brief. Bulk reminders. Account jobs. Calculations in code.'],
    ['Administration and guests', 'FR-24, FR-32', 'Unanswered questions and source conflicts. Guest application and status.'],
], [24, 26, 50], small=True)
h3('4.3.6 Non-functional requirements')
table('Non-functional requirements', ['ID', 'Quality', 'Target'], [
    ['NFR-01', 'Performance', 'First visible token in 3 seconds or less, and a complete reply in 10 seconds or less for a retrieval answer and 6 seconds or less for a records answer (95th percentile). Ten concurrent chats with no failed request. These targets are proposals until the model test in week 2.'],
    ['NFR-02', 'Security', 'OpenID Connect with signed tokens that expire within 15 minutes. TLS 1.2 or higher for browser traffic. No password stored by the application. Of 30 cross-account attempts and 10 attempts to reach a tool of a higher role, none can succeed.'],
    ['NFR-03', 'Usability', 'A first-time student books a study room in 90 seconds or less and in 4 messages or fewer, with no written instructions. At least 4 of 5 test users succeed.'],
    ['NFR-04', 'Availability', 'The stack starts from one docker compose command within 5 minutes. A restart loses no reservation and no submitted request. If the model is limited, the system says so within 10 seconds and offers a person.'],
    ['NFR-05', 'Accuracy', 'Routing accuracy of 90 percent or higher on 100 labelled messages. At least 80 percent of 50 test questions answered correctly with a valid citation, scored by two raters and reported separately for English and Thai.'],
], [10, 16, 74], small=True)
h3('4.3.7 Traceability')
p('Each problem leads to objectives, and each objective leads to requirements. The table shows the links, so that no requirement stands without a reason and no problem stands without an answer.')
table('From problem to objective to requirement', ['Problem', 'Objectives', 'Requirements'], [
    ['Services are split across separate systems', '2, 3', 'FR-07 to FR-10, FR-14, FR-16, FR-17'],
    ['Information is hard to find', '1', 'FR-04, FR-05, FR-06, FR-25'],
    ['Cases are hard to share', '3, 4', 'FR-11, FR-12, FR-13, FR-20, FR-23'],
    ['Staff and instructors repeat routine work', '5', 'FR-19, FR-27 to FR-30'],
    ['The project must be affordable and measurable', '6, 7', 'NFR-01 to NFR-05, FR-33'],
], [40, 16, 44], small=True)

h2('4.4 Design')
h3('4.4.1 Design principles')
ul(['Conversation first, in plain text. LINE and Telegram carry text only, with no buttons and no cards. The user types yes to agree and can still send a photo.',
    'One supervisor, four specialists. The Knowledge agent reads documents. The Records agent reads data. The Booking agent and the Request agent write, and only after a yes.',
    'The role decides the tools. The login token sets the role, and a role middleware removes every tool that the role cannot use.',
    'The subject comes from the token. A tool never takes the identity of a user from the text of a message.',
    'Every write is confirmed and recorded. A write asks for a yes, runs inside one transaction and leaves an audit record.',
    'A person decides money. The assistant never reads a payment slip and never decides on a payment.',
    'Two engines, written once. One reservation engine and one request state machine cover every feature.'])
h3('4.4.2 Architecture')
p('A user reaches the system through the public site, the student portal or a chat channel. Chatwoot owns the three channels and the human handoff, and it calls our application by webhook. '
  'The portal and the consoles call the REST API directly. The API checks the access token with Keycloak and passes the message to the supervisor. '
  'The supervisor reads the role and calls one of the four agents as a tool. A validator checks the arguments before a tool runs. '
  'Writes run in one transaction and leave an audit record. A model adapter holds the OpenRouter key and the model name. A worker sends reminders, retries failed questions, and reads uploaded documents.')
img('d01_architecture.png', 15.5, 'The architecture. The React application and Chatwoot are on top, the FastAPI application with the supervisor and four agents is in the middle, and the data stores are at the bottom.')
table('Technology choices and reasons', ['Layer', 'Choice', 'Reason'], [
    ['Backend', f'Python 3.12, FastAPI {R["fastapi"]}', 'The agent tools are strongest in Python. FastAPI gives typed, documented endpoints.'],
    ['Agents', f'LangChain and LangGraph {R["langchain"]}', 'One LangChain supervisor calls the sub-agents as tools, and a role middleware filters the tools. We chose this over the langgraph-supervisor library, which is no longer maintained.'],
    ['Model', f'OpenRouter, free tier {R["openrouter"]}', 'Hosted models follow tool instructions better than a small local model. The model is chosen by testing in week 2.'],
    ['Data', f'PostgreSQL 16 with pgvector {R["postgres"]} {R["pgvector"]}', 'One engine holds records and document vectors, so a booking and a search share one transaction model.'],
    ['Identity', f'Keycloak, OIDC {R["keycloak"]} {R["oidc"]}', 'No passwords in our code. An administrator creates the accounts.'],
    ['Channels', f'Chatwoot, self-hosted {R["chatwoot"]}', 'Web, LINE and Telegram and human handoff in one service.'],
    ['Frontend', f'React with Vite {R["react_lib"]} {R["vite"]}', 'One application. Keycloak roles gate the routes.'],
    ['Deployment', f'Docker Compose, ngrok {R["docker"]}', 'One command starts everything. ngrok carries the channel webhooks during development.'],
    ['Testing', 'pytest, Locust', 'Automated tests, and a load test for concurrent chats.'],
], [14, 32, 54], small=True)
h3('4.4.3 Agents and routing')
p('The supervisor reads the language and the role, loads memory and splits the message into tasks. It sends each task to a specialist agent. '
  'A write needs a yes. When a tool fails, the agent saves the question and retries every five minutes. When the model is rate limited, the assistant says so and offers a person.')
table('The supervisor and the four agents', ['Agent', 'Job', 'Rights'], [
    ['Supervisor', 'Reads the message and the role, splits it into tasks and calls the right agent as a tool.', 'Routes only'],
    ['Knowledge', 'Finds passages in the university documents and returns an answer with its source.', 'Read'],
    ['Records', 'Returns the own record, timetable, fees and loans, the catalogue, and the attendance of an own course.', 'Read only'],
    ['Booking', 'Lists free slots and books or changes an advisor appointment or a study room.', 'Write, after a yes'],
    ['Request', 'Handles document requests, loan renewals, payment records, approvals and bulk jobs.', 'Write, after a yes'],
], [16, 62, 22], small=True)
img('d03_supervisor.png', 17, 'Supervisor routing and tool selection. The flow includes the handoff check, the role middleware, the confirmation before a write and the audit record.')
h3('4.4.4 Data model')
p('The data model has 44 entities in six groups. The groups are shown on separate pages in the full diagram and in an overview. '
  'Three rules shape the model. One slot has at most one reservation. A document passage keeps its source. Every agent step is stored.')
table('Entity groups of the data model', ['Group', 'Entities', 'What it holds'], [
    ['People and access', '7', 'Users, roles, student and staff profiles, channel links.'],
    ['Bookings', '5', 'Resources, slots, reservations and their events.'],
    ['Requests and money', '7', 'Service requests, request events, charges, payment records.'],
    ['Conversations and memory', '7', 'Conversations, messages, memory facts, reminders, watches.'],
    ['Documents and knowledge', '5', 'Documents, passages with vectors, unanswered questions, source conflicts.'],
    ['Study, library and control', '13', 'Courses, enrolments, attendance, loans, the catalogue, advising, audit and reply records.'],
], [28, 12, 60], small=True)
img('er_overview.png', 16.5, 'The entity relationship diagram, overview. The full diagram has one page for each of the six groups.')
h3('4.4.5 State machines')
p('Four state machines describe how data changes. A request moves through four states: Submitted, Under review, Ready and Collected. A charge is Open until a staff member checks a slip, tells the assistant and says yes, and then it becomes Paid. '
  'A conversation is owned by the assistant, waits for staff, or is owned by staff. A reservation is Open, Confirmed, Cancelled or Completed.')
grid('State diagrams. Top left: a request. Top right: a charge and its payment record. Bottom left: a conversation. Bottom right: a reservation.', [
    ('d06_state_request.png', 'Request'), ('d07_state_payment_check.png', 'Charge and payment record'),
    ('d08_state_conversation.png', 'Conversation owner'), ('d09_state_reservation.png', 'Reservation')], cm=7.6)
h3('4.4.6 Security design')
ul(['Keycloak signs every user in with OpenID Connect. Tokens are signed and expire within 15 minutes.',
    'The API refuses a request without a valid token and refuses a call that the role does not permit.',
    'The role middleware gives each role its own tool list. No tool accepts a free-form query.',
    'A tool reads the subject from the token. It never reads it from the message text.',
    'Every write, every personal read and every blocked call leaves an audit record.',
    'A payment slip is stored privately. No agent reads it.',
    'Personal identifiers stay out of the logs. All browser traffic uses TLS.'])
h3('4.4.7 Deployment')
p('Docker Compose runs ten containers on one host: the React build, the API, one worker, the application database, Keycloak with its database, and Chatwoot with its web, worker, Redis and database containers. '
  'The model is the one outside service. An ngrok tunnel carries the LINE and Telegram webhooks to the host during development.')
img('d10_deployment.png', 16.5, 'Deployment with Docker Compose on one host. The model service, the channel platforms and the browsers are outside the host.')

h2('4.5 Diagrams')
p('We drew 12 diagrams. Mermaid draws most of them from text source, so that the source is kept in version control and the picture is rebuilt from it. The use case diagram is drawn by hand in draw.io '
  f'{R["mermaid"]} {R["drawio"]}. The source files are in the folder design/diagrams of the repository. '
  'The pictures are large, so zoom in the PDF to read the small text.')
table('The 12 diagrams', ['No.', 'Diagram', 'What it shows', 'Where'], [
    ['1', 'Architecture', 'Parts of the system and how they connect.', 'Figure 4.1'],
    ['2', 'Entity relationship', '44 entities in six groups.', 'Figure 4.3'],
    ['3', 'Supervisor routing', 'How a message reaches an agent and a tool.', 'Figure 4.2'],
    ['4', 'Sequence of one message', 'One message from LINE to the reply.', 'Figure 4.7'],
    ['5', 'Sequence of a booking', 'Two students and one slot.', 'Figure 4.8'],
    ['6', 'State of a request', 'Four states of a service request.', 'Figure 4.4'],
    ['7', 'State of a charge', 'Open and Paid, with the slip flow.', 'Figure 4.4'],
    ['8', 'State of a conversation', 'Who owns a conversation.', 'Figure 4.4'],
    ['9', 'State of a reservation', 'Open, Confirmed, Cancelled, Completed.', 'Figure 4.4'],
    ['10', 'Deployment', 'Containers on one host.', 'Figure 4.5'],
    ['11', 'Access map', 'What each role can reach.', 'Figure D.1'],
    ['12', 'Use cases', 'Six actors and their use cases.', 'Figure 4.6'],
], [7, 25, 48, 20], small=True)
img('d12_use_case.png', 17, 'The use case diagram. Six actors stand outside the system boundary, and each one has its use cases.')
img('d04_sequence_message.png', 16.5, 'Sequence of one chat message, from the channel to the reply.')
img('d05_sequence_booking.png', 16.5, 'Sequence of a booking. When two students pick the same slot, the lock lets one transaction commit.')

h2('4.6 Prototype method')
p('The midterm needs no code. The workstream was a clickable prototype that explains the project workflow. We built it in Figma in two files: a library and a prototype. '
  f'The library holds the variables, the styles and the components {R["figma"]}. The prototype file holds the frames and the links.')
ul(['Design system. Variables for spacing, radius, motion and size, 79 raw colours, 37 meaning-based colours with a light and a dark mode, and 392 component values. Inter text styles and shadow styles. '
    f'Icons come from Lucide {R["lucide"]}. The primary colour is teal, the secondary is charcoal and the accent is lime. Lime is used only as a fill with dark text.',
    'Components. 73 components in 50 sets at version 1.4.0 of 17 October 2026, such as buttons, inputs, chat bubbles, a status timeline and phone frames for LINE and Telegram.',
    f'Accessibility. We aimed for the contrast of WCAG 2.2 level AA {R["wcag"]}. A check of 58 colour pairs in both modes passed, with a lowest ratio of 3.67 to 1.',
    'Stories. Each story is one section with a bar at the bottom that shows the actor, the channel, the step and a Next button. Chat frames on every channel are plain text.',
    'Audit. After each change we checked the links for breaks, the frames for a way out, the frames for reachability from a flow start, and the text for overflow and for unbound styles.'])

# ================================================================ 5
h1('5. Results')
h2('5.1 Survey results')
p(f'The survey shows a clear pattern. Universities have the basic services. {TOT[0]} of 17 let a student submit a request through a real online form, {TOT[2]} of 17 allow a room to be booked online, and {TOT[3]} of 17 run an assistant or an official chat channel. '
  f'The gap is in the last three questions. None of the 17 universities scored a full tick on C5, C6 or C7. Only {TOT[1]} of 17 show the state of a request, and all three are outside Thailand.')
table('Survey results: universities that offer each capability (full ticks)', ['Code', 'Capability', 'Full ticks', 'Partial'], [
    ['C1', 'Submit a request online through a real form', f'{TOT[0]} of 17', str(PART[0])],
    ['C2', 'See the state of the request afterwards', f'{TOT[1]} of 17', str(PART[1])],
    ['C3', 'Book a room online', f'{TOT[2]} of 17', str(PART[2])],
    ['C4', 'An assistant or an official chat channel', f'{TOT[3]} of 17', str(PART[3])],
    ['C5', 'The assistant answers from the own rules and shows the rule', '0 of 17', str(PART[4])],
    ['C6', 'The assistant completes a request in the chat', '0 of 17', str(PART[5])],
    ['C7', 'Services are reachable from one place', '0 of 17', str(PART[6])],
], [8, 56, 18, 18], small=True)
img('chart_survey.png', 14, 'Number of universities, out of 17, that offer each capability. The first four are common. The last three are missing everywhere.')
p('Four universities stand out. KMUTNB takes transcript requests in person at the counter. Srinakharinwirot has no online request route that we found, and its room booking is for staff, not students. '
  'At Bangkok University an online request means an email with a photo of a bank transfer slip. KMUTT states that its library rooms are walk-in only. '
  'The three partial marks on C6 are the LINE bots at KMUTNB and Buriram Rajabhat, which run fixed scripts, and the NUS chat service, which takes a request in chat but answers outside the chat. Appendix A has the full table with notes for each university.')
h2('5.2 Feasibility results')
p('The feasibility study ended with the recommendation to proceed with adjustments. The main findings are in the table.')
table('Main feasibility findings', ['Dimension', 'Finding'], [
    ['Technical', 'The stack is free or open source. The code is two processes from one code base. The free model tier is the main unknown, with a limit of 20 requests a minute.'],
    ['Operational and resource', 'The build budget is zero, with one optional purchase of 10 credits. Staff get one page of training for four actions. Students need none.'],
    ['Time', 'Ten weeks, with week 2 for measuring and week 10 as a buffer. A cut order is proposed for a slip.'],
    ['Data and risk', 'All data is made up. Eight risks are listed. Two are rated high and high: scope creep and a scope too large for ten weeks.'],
], [24, 76], small=True)
h2('5.3 Requirements results')
table('Requirements specification in numbers', ['Item', 'Count'], [
    ['Functional requirements', '33 (19 core, 14 extended)'],
    ['Non-functional requirements', '5'],
    ['User stories', '10'],
    ['Use cases described in full', '2 (UC-01 and UC-02)'],
    ['Actors in the use case diagram', '6'],
    ['Stakeholder classes', '5'],
    ['Objectives', '7'],
], [60, 40], small=True)
h2('5.4 Design results')
p('The design is complete at the level that the midterm asked for. It has 12 diagrams, a data model of 44 entities in six groups, four state machines and a security design. '
  'The agent design has one supervisor and four agents, with a role middleware that gives each of four roles its own tool set. Ten containers form the deployment.')
h2('5.5 Technical test of Chatwoot')
p(f'Chatwoot is the central part of the channel design, so we tested it for one day on 15 and 16 October 2026. Chatwoot Community Edition ran in Docker on one laptop behind an ngrok address. '
  f'A LINE Official Account and a Telegram bot were connected as two inboxes {R["chatwoot"]} {R["line"]} {R["telegram"]}. The tests used made-up data.')
table('Results of the Chatwoot test', ['No.', 'Check', 'Result'], [
    ['1', 'LINE text in and out', 'Passed'],
    ['2', 'LINE photo in and out', 'Passed'],
    ['3', 'Telegram text in and out', 'Passed'],
    ['4', 'Telegram photo in and out', 'Passed'],
    ['5', 'Quick-reply buttons on LINE', 'Passed'],
    ['6', 'Quick-reply buttons on Telegram', 'Passed'],
    ['7', 'Cards on LINE', 'Failed. Only the plain text arrives.'],
    ['8', 'Cards on Telegram', 'Failed. Only the plain text arrives.'],
    ['9', 'Handoff with an agent bot', 'Passed. A new conversation stays pending while the bot answers.'],
    ['10', 'A failing bot address', 'Passed. Chatwoot opens the conversation for a person, which is an automatic handoff.'],
    ['11', 'Merge of one contact across LINE and Telegram', 'Passed. One contact holds both inboxes.'],
], [7, 43, 50], small=True)
p('Nine of 11 checks passed. The two failures, cards on both channels, led to a design decision: LINE and Telegram carry plain text only. '
  'The test also showed that Chatwoot sends each LINE message as a push message, and push messages count against the monthly quota of the LINE plan. This is risk R7. '
  'The test did not cover the speed and the tool calling of free models, because it needs the OpenRouter key.')
h2('5.6 Prototype results')
p('The prototype has 270 frames in 12 stories. Seven stories are for students (S1, S3 to S6, S8 and S9), three are for staff (T1 to T3) and two are for instructors (I1 and I2). '
  'The public site, the portal and the consoles also have dark versions. The Prototype page holds 4,258 links and 24 flow starting points. The final check found no broken link, no frame without a way on, and no frame that a flow cannot reach.')
table('The 12 prototype stories', ['Code', 'Story', 'Channels', 'Frames'], [
    ['S1', 'Payment slip, from the student to the database', 'LINE, staff console, web portal', '8'],
    ['S3', 'Own record, not someone else\'s', 'Web portal chat', '4'],
    ['S4', 'Book a study room on the web', 'Web portal chat', '6'],
    ['S5', 'Book a study room on LINE', 'LINE', '3'],
    ['S6', 'Two students, one room', 'LINE and Telegram', '3'],
    ['S8', 'A what-if grade question', 'Telegram', '2'],
    ['S9', 'A tool fails and the assistant recovers', 'LINE', '2'],
    ['T1', 'Staff ask the assistant in the console', 'Staff console, LINE', '4'],
    ['T2', 'Staff send a fee reminder', 'LINE and Telegram', '5'],
    ['T3', 'The registrar sends a Dean list notice', 'Staff console, LINE', '4'],
    ['I1', 'An instructor asks about tomorrow\'s classes', 'LINE', '1'],
    ['I2', 'An instructor sends an absence reminder', 'LINE', '5'],
], [9, 47, 34, 10], small=True)
p('Each story shows one idea. S1 follows a slip through three people and the database. S3 shows that a student can read the own record and that a request for the record of another student is refused and logged. '
  'S6 shows that two students cannot book the same room. T2 shows one staff message that reaches two students on two channels. I2 shows a count done in code, a rule from the handbook and a reminder that is sent after a yes. Appendix E shows a frame from each story.')
grid('Frames from the prototype. Left: the public home page. Right: the student dashboard.', [
    ('shots/home.png', 'Home page'), ('shots/dashboard.png', 'Student dashboard')], cm=8.0)
h2('5.7 Planned measurements')
p('The build phase measures the targets that we set. The table shows each target and its present status.')
table('Targets and status', ['Target', 'Measure', 'Status'], [
    ['Answer accuracy', '80 percent of 50 questions correct with a citation', 'Not measured yet. The test set is planned for week 1 to 2.'],
    ['Routing accuracy', '90 percent of 100 labelled messages', 'Not measured yet.'],
    ['Speed', '3 seconds to the first token, 10 seconds for a complete reply', 'Not measured yet. These are proposals.'],
    ['Security', '0 of 40 access attempts succeed', 'Not tested yet. The negative test suite is planned for week 9.'],
    ['Usability', '4 of 5 users book a room in 90 seconds', 'Not tested yet. Planned for week 9.'],
    ['Start time', 'One command starts the stack within 5 minutes', 'Not tested yet.'],
], [20, 44, 36], small=True)

# ================================================================ 6
h1('6. Discussion')
h2('6.1 Do the results answer the problems?')
p('The survey supports all three problems with evidence. The design answers each one, but only the design is checked so far. The table shows the state of each answer.')
table('Problems, design answers and the state of the proof', ['Problem', 'Design answer', 'State of the proof'], [
    ['Services are split apart', 'One assistant and one portal reach all services through four agents and two engines.', 'Shown in 12 prototype stories. Not yet built.'],
    ['Information is hard to find', 'The Knowledge agent answers from retrieved passages and cites the section. It refuses when no source fits.', 'Shown in the design. Accuracy is not yet measured.'],
    ['Cases are hard to share', 'A request has four states and a history. Staff take over with a summary and a draft. Memory carries facts across days.', 'Shown in the design and the prototype. Not yet built.'],
], [24, 46, 30], small=True)
p('We therefore claim that the problem is real and that the design addresses it. We do not claim that the system works better than the existing systems. That claim needs the measurements in section 5.7.')
h2('6.2 Comparison with the literature')
p('The published Thai chatbots use fixed intents. Their strength is that they are simple and predictable. Our design trades some of that predictability for coverage. '
  'Because the Knowledge agent retrieves from the documents, a new question needs no new intent, and a new document needs no new flow. '
  'The price is a new kind of risk: a model can choose a wrong tool or write a wrong answer. We answer this risk with design rules. The model never decides on money. Every write asks for a yes. Every policy answer shows its source, so that a user can check it. '
  f'The review of Peyton et al. {R["peyton"]} points to the same direction, which is to use the data that universities already hold and newer generative models.')
h2('6.3 Design decisions and trade-offs')
table('Main design decisions and their trade-offs', ['Decision', 'Benefit', 'Cost'], [
    ['Plain text on LINE and Telegram', 'Works through Chatwoot. Nine of 11 checks passed, and cards failed on both channels.', 'No buttons or cards. The user types yes. Rich cards live only in the web portal.'],
    ['Payment slip checked by a person', 'The assistant never decides on money. The record is written only after a yes and leaves an audit record.', 'Staff still read each slip. The assistant saves the typing and the second system.'],
    ['One supervisor that calls agents as tools', 'One program to debug. No library that is no longer maintained.', 'The supervisor makes one more model call for each turn, which uses more of the free quota.'],
    ['Keycloak for every user', 'No passwords in our code. One role source for web, LINE and Telegram.', 'The IT team must run one more service. Chatwoot has no Keycloak sign-in, so the IT team has its own login.'],
    ['OpenRouter free tier', 'Zero build cost. No graphics card needed.', 'Rate limits and the chance that a free model is withdrawn. A production service needs a paid tier.'],
    ['Two engines for all features', 'Each feature is a tool and a table on an existing agent.', 'A feature that does not fit a booking or a request state needs new work.'],
], [24, 40, 36], small=True)
h2('6.4 Use by an existing university')
p('A university that already has a website and a database will ask how to connect the system to what it runs. We have no ready-made connectors. Integration with a real student information system is planned for Project II. '
  'The design below is a proposal. We have not built or tested it.')
table('How an existing university can connect the system (proposal)', ['Part', 'How it connects'], [
    ['Website', 'The Chatwoot web widget is one script tag, so the university adds the chat to its own site without changing the rest. LINE and Telegram need only the bot accounts of the university.'],
    ['Rules and handbooks', 'The ingestion worker reads the documents. The Knowledge agent works from the first day and needs no access to the database of the university.'],
    ['Login', 'Keycloak can connect to an existing login through LDAP or Active Directory, or through SAML or OIDC. We map the existing groups to our four roles.'],
    ['Student data', 'Every tool reads and writes through one tool layer. In this proposal, we replace the data functions of that layer with an adapter to the student system. The adapter uses read-only database views, the API of that system, or a nightly copy. We start read-only and pilot one service.'],
    ['Our 44 tables', 'An adopting university maps only the few tables that it needs, such as user, student record, course, enrolment and loan.'],
], [22, 78], small=True)
p('The main risk is the mapping work, because every university stores its data in a different shape. This is why we propose to start read-only and with one office.')
h2('6.5 Limitations')
ul(['The survey used public pages only. A university can offer more behind a student login than we saw. A cross means that we found no public evidence.',
    'We did not survey students. The survey measures what the systems do, not what students feel.',
    'All data is made up. We can show that the system works on clean data, but not how it copes with messy real records.',
    'The prototype shows the intended behaviour. It does not show how a real model behaves, so the quality of answers is untested.',
    'The speed targets and the cut order are proposals that the team has not confirmed.',
    'Thai quality is expected to be lower than English quality. The build phase measures the gap.',
    'We write the test set ourselves. Two people score the answers separately, which reduces our bias but does not remove it.',
    'The usability test has five users. This finds the big problems but is too small to be representative.'])
h2('6.6 Ethics and privacy')
p('The project uses no real student data. The persona in the prototype is a member of the team who agreed to the use of the name. '
  'The design treats the data as if it were real. Access control is built first, and every personal read and write is recorded. '
  'A hosted model receives the text of every conversation, so only made-up text goes to it in Project I. A real deployment needs a data agreement with the model provider.')

# ================================================================ 7
h1('7. Conclusion')
p('The project set out to make student services reachable in one conversation. We showed with a survey of 17 university websites that the basic services exist, and that the gap is in assistants that answer from the own rules of a university, complete a task in the chat and bring the services together. '
  'We checked that a four-person team can address this gap with free and open-source tools in ten weeks, and we wrote the requirements and the scope. '
  'We designed one supervisor with four agents, a role-based tool layer, a data model of 44 entities and a deployment of ten containers. '
  'We tested the channel layer with real LINE and Telegram accounts, and we built a clickable prototype that shows 12 stories for students, staff and instructors.')
p('The main contribution is a design that is checked against evidence and is ready to build. The main limit is that it is a design. The accuracy, the speed and the security of the system are still to be measured.')
h2('7.1 Next steps')
ul(['Assign an owner to each of the four build tracks.',
    'Confirm the cut order and the performance targets.',
    'Decide whether to buy about 10 OpenRouter credits for the model tests.',
    'Decide how the backend handles the LINE push-message quota.',
    'Choose the production database host. Docker Compose is the choice for development and the demonstration.',
    'Build the core in weeks 1 to 5, the channels and roles in weeks 6 to 8, and the extended features and the measurements in weeks 9 and 10.',
    'In Project II, add the remaining features, an adapter for an existing university, deeper tests, a usability study with more users, and a pilot with one office.'])

# ================================================================ 8
h1('8. References')
refs([f'{R[k]} {t}' for k, t in REFS])
p('Web addresses in this list are the official pages of each tool or standard. The websites of the 17 universities in the survey are listed in Appendix A.')

# ================================================================ 9
h1('Appendix A. The survey of 17 university websites')
p('Checked on 5 and 6 October 2026 with public pages only. A tick means that the capability is present. A tilde means that it is partly present. A cross means that it is not offered, or that we found no public evidence.')
sym = {'Y': '✓', 'N': '✗', 'P': '~'}
table('Full survey table', ['University', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'Evidence and notes'],
      [[n] + [sym[c] for c in m] + [note] for n, m, note in SURVEY] + [['Full ticks out of 17'] + [str(t) for t in TOT] + ['Partial marks: C1 2, C2 1, C4 1, C6 3, C7 1.']],
      [14, 5, 5, 5, 5, 5, 5, 5, 51], small=True)
p('Sources, all checked on 5 and 6 October 2026. Thailand: reg.chula.ac.th, reg.tu.ac.th, graduate.mahidol.ac.th, grad.ku.ac.th, regis.kmutt.ac.th, reg.kmitl.ac.th, registrar.au.edu, bulinks.bu.ac.th, lib.swu.ac.th, acdserv.kmutnb.ac.th, stou.ac.th, oapr.bru.ac.th. '
  'International: nusit.nus.edu.sg, nus.edu.sg/osa, gradresearch.unimelb.edu.au, library.unimelb.edu.au, sis.utoronto.ca, libcal.library.utoronto.ca, studentsupport.manchester.ac.uk, registrar.asu.edu, ssi.asu.edu.')

h1('Appendix B. Functional requirements')
FR = [
    ('FR-01', 'Sign in through Keycloak. Reject a request without a valid token.'),
    ('FR-02', 'One role per account. Reject a call that the role does not permit.'),
    ('FR-03', 'Route each task to the Knowledge, Records, Booking or Request agent, and store the route.'),
    ('FR-04', 'Answer a policy question only from retrieved passages, with the source title and section.'),
    ('FR-05', 'Refuse and offer a person when no passage scores above the threshold.'),
    ('FR-06', 'Accept English and Thai, and reply in the language of the message.'),
    ('FR-07', 'Return the own timetable, registration, fees and loans. Refuse another student.'),
    ('FR-08', 'List free slots for an advisor appointment or a study room.'),
    ('FR-09', 'Reserve a slot in one transaction. Reject a second reservation of the same slot.'),
    ('FR-10', 'Cancel or reschedule only the own reservation, before the cut-off.'),
    ('FR-11', 'Hold a service request in one of four states: Submitted, Under review, Ready, Collected.'),
    ('FR-12', 'Tell the student on the original channel within 60 seconds of a state change.'),
    ('FR-13', 'Hand a chat to staff on request or on low confidence. Staff reply from the console.'),
    ('FR-14', 'Use the web widget, LINE and Telegram through Chatwoot, with one history per student.'),
    ('FR-15', 'Ask for a yes before every write. Write an audit record.'),
    ('FR-16', 'Search the library catalogue, read only.'),
    ('FR-17', 'Renew a loan when the rules allow it, after a yes.'),
    ('FR-18', 'Payment slip: the student sends it, staff check it, staff ask the assistant to record it after a yes. The assistant never reads the image.'),
    ('FR-19', 'Give each role its own tool set, including staff, instructors and administrators.'),
    ('FR-20', 'Keep facts from a chat and load them in the next conversation, keyed to the account.'),
    ('FR-21', 'Send reminders and tell a watching student when a request changes.'),
    ('FR-22', 'Keep a question when a tool fails. Retry every 5 minutes and send the answer later.'),
    ('FR-23', 'Give staff a summary and a draft reply when they take over a chat.'),
    ('FR-24', 'Record unanswered questions and source conflicts for an administrator.'),
    ('FR-25', 'Upload, split, embed and index a document in the background.'),
    ('FR-26', 'Accept a file or photo for an open request and attach it for staff.'),
    ('FR-27', 'Tell an instructor who missed a class and who is near the absence limit. Send a warning after a yes.'),
    ('FR-28', 'Prepare an advising brief, flag advisees by rules, and store a study plan that the advisor approves.'),
    ('FR-29', 'Send a bulk reminder to a named group after showing the size and a sample, and after a yes.'),
    ('FR-30', 'Manage accounts and roles, create accounts from a file after a yes, and read the system status and the audit log.'),
    ('FR-31', 'Compute grade sums, what-if grades and graduation plans in code, not in the model.'),
    ('FR-32', 'Let a guest read public pages, apply, check an application and send a message, without a login.'),
    ('FR-33', 'Record the route, steps and model use of every reply, and let a user rate a reply.'),
]
table('The 33 functional requirements, in short', ['ID', 'Requirement'], [list(x) for x in FR], [10, 90], small=True)

h1('Appendix C. Use cases')
h2('UC-01 Reserve a bookable resource')
p('Actors. Primary: student. Secondary: the resource owner. Supporting: Keycloak, PostgreSQL, OpenRouter. '
  'Precondition. The student has an account that an administrator created and is signed in. The resource owner has published at least one availability window. '
  'Postcondition on success. Exactly one reservation exists for the slot and belongs to this student, the slot is no longer available, and an audit record and a confirmation exist. On failure no reservation is created.')
ol(['The student writes that they want a study room on Thursday afternoon.',
    'The supervisor classifies the message as a booking and routes it to the Booking agent.',
    'The Booking agent reads the student identifier from the verified token.',
    'The agent identifies the resource type and queries the free slots for the date range.',
    'The agent lists up to five options as plain text.',
    'The student replies with one option, and the agent repeats the choice and asks for a yes.',
    'The student types yes.',
    'The agent opens a transaction, locks the slot, confirms that it is still free, writes the reservation and commits.',
    'The agent writes an audit record of actor, action, target and time.',
    'The system confirms the resource, day, time and place, and states the cancellation cut-off.'])
table('Alternative and exception flows of UC-01', ['Flow', 'Condition', 'What happens'], [
    ['A1', 'The slot is taken during selection (step 8)', 'The lock shows that it is not free. The transaction rolls back, the agent reports the conflict, asks the database again and returns to step 5.'],
    ['A2', 'No slot is free in the range (step 4)', 'The agent says so, offers the next period and returns to step 4.'],
    ['A3', 'The resource or the date is unclear (step 4)', 'The agent asks which type is meant, or states the exact date range and asks to confirm.'],
    ['A4', 'The student answers no (step 7)', 'The agent writes nothing and offers other slots.'],
    ['E1', 'The session has expired (step 3)', 'The token is invalid. The system does not guess an identity and asks the student to sign in again.'],
    ['E2', 'The student already holds an overlapping reservation (step 8)', 'The agent refuses the second one, shows the first and offers to reschedule.'],
    ['E3', 'The model is limited, or the arguments are malformed', 'The adapter retries, then the assistant says within 10 seconds that it is limited and offers a person. Malformed arguments are rejected and retried once, then a person takes over.'],
    ['E4', 'The database is unavailable (step 8)', 'The transaction rolls back. The system says that the booking did not complete. No partial state is written.'],
], [8, 34, 58], small=True)
h2('UC-02 Record a payment after a slip')
p('Actors. Primary: staff member. Secondary: the student who sent the slip. Supporting: Chatwoot, Keycloak, PostgreSQL, OpenRouter. '
  'Precondition. The student has an open charge. The staff member is signed in with the role staff. The student sent the slip as a photo, and a staff member checked it in a normal chat and replied by hand. '
  'Postcondition on success. One payment record and one audit record exist, the charge is Paid and the balance changed.')
ol(['The student sends the slip photo on LINE. The agent does not read the image, tells the student that staff will reply, and leaves the chat for staff.',
    'A staff member opens the chat in the console, checks the slip against the bank statement and replies by hand.',
    'In a separate assistant chat, the staff member writes that student 67111411 paid this semester\'s fee and asks to record it.',
    'The role middleware gives the supervisor the staff tool set, and the supervisor routes the message to the Request agent.',
    'The Request agent finds the student and reads the open charge.',
    'The assistant states the student, the charge and the amount, and asks for a yes.',
    'The staff member types yes.',
    'The Request agent writes the payment record and an audit record in one transaction, and the charge becomes Paid.',
    'The assistant confirms the new balance to the staff member.'])
p('Exceptions. If the identifier matches no student or two students, the assistant asks for the full identifier and writes nothing. If the student has no open charge, the assistant says so. '
  'If the answer is no, nothing is written. If a record already exists, the transaction rejects a second one. If the account is not staff, the role middleware removes the tool, the assistant refuses and the attempt is written to the audit log. '
  'If the model is limited or the database is down, no partial state is written.')

h1('Appendix D. Diagram source code and the access map')
p('The diagrams are kept as text, so that a change is visible in version control. The listings show the Mermaid source of the supervisor routing diagram and of three state diagrams. The other sources are in the folder design/diagrams of the repository.')
CODE = lambda n: open(os.path.join(ROOT, 'design', 'diagrams', n)).read().rstrip('\n')
code(CODE('03_supervisor.mmd'), 'Mermaid source of the supervisor routing diagram (03_supervisor.mmd)')
code(CODE('06_state_request.mmd'), 'Mermaid source of the request state diagram (06_state_request.mmd)')
code(CODE('08_state_conversation.mmd'), 'Mermaid source of the conversation state diagram (08_state_conversation.mmd)')
code(CODE('09_state_reservation.mmd'), 'Mermaid source of the reservation state diagram (09_state_reservation.mmd)')
img('d11_access_map.png', 9.5, 'The access map. It shows what each role can reach.')

h1('Appendix E. Prototype screenshots')
p('Each picture is one frame of the Figma prototype. The bar at the bottom of each frame shows the actor, the channel and the step. The frames use the made-up student Wai Yan Lynn, number 67111411.')
SH = [
    ('S1.1 The student sends a payment slip on LINE', 's1_1'), ('S1.3 Staff see the slip in the inbox', 's1_3'),
    ('S1.7 The assistant writes the record after a yes', 's1_7'), ('S3.4 Access to another student is refused and logged', 's3_4'),
    ('S4.3 Free rooms are offered on the web', 's4_3'), ('S5.2 The assistant lists rooms as text on LINE', 's5_2'),
    ('S6.2 One student is booked and one is told that it is gone', 's6_2'), ('S8.1 A what-if grade question on Telegram', 's8_1'),
    ('S9.1 A tool fails and the assistant says so', 's9_1'), ('T1.2 An approval waits for a yes', 't1_2'),
    ('T1.4 The student hears about it on LINE', 't1_4'), ('T2.3 The reminder is sent after a yes', 't2_3'),
    ('T2.5 John reads the reminder on Telegram', 't2_5'), ('T3.3 The Dean list message is sent after a yes', 't3_3'),
    ('I1.1 An instructor asks about tomorrow\'s classes', 'i1_1'), ('I2.3 A reminder waits for a yes', 'i2_3'),
]
for c, f in SH:
    img(f'shots/{f}.png', 13, c)

h1('Appendix F. Project links and repository')
table('Links', ['Item', 'Link'], [
    ['Presentation slides (Canva)', 'https://canva.link/m4d5yphk4qiojt4'],
    ['Clickable prototype (Figma)', 'https://www.figma.com/design/nDM8Bg8Or66Nk5j0d2CB4m/Thales-University-Prototype?node-id=0-1&t=krdn838rmwVghV5m-1'],
    ['Project repository (GitHub)', 'https://github.com/SaiWaiYanLynn/smart-university-website'],
], [32, 68], small=True)
table('Main folders of the repository', ['Folder', 'Content'], [
    ['docs/submitted', 'The documents that the instructor received: the first feasibility report and the survey report.'],
    ['docs/working', 'Feasibility report version 3 and the build scripts of the reports.'],
    ['design/diagrams', 'Mermaid and draw.io sources and rendered pictures of the 12 diagrams.'],
    ['design/slides', 'The build code and the pictures of the presentation decks.'],
    ['design/figma-keys.json', 'The publish keys and node numbers of the two Figma files.'],
], [28, 72], small=True)
