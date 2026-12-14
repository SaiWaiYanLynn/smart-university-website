# Thales University prototype

A working prototype of the Smart University Website. The frontend is React and Vite. The backend is FastAPI with SQLite.
All data is sample data about the fictional Thales University. The demo clock starts on Tuesday 15 December 2026, 09:00, the day of the final presentation.

## Run it

You need Node and uv. The first time, install the parts:

```bash
cd app/backend && uv sync
cd ../frontend && npm install
```

Then start both servers with one command and open http://127.0.0.1:5173 :

```bash
app/dev.sh
```

Accounts (the password is `thales`): students Wai Yan Lynn `67111411` and John `67111422`; staff Sarah K. `sarah.k` (Student Services), Emma P. `emma.p` (Registrar), David T. `david.t` (Finance) and Lucy L. `lucy.l` (Library); instructors Dr. Adams `dr.adams` and Dr. Stone `dr.stone`; and the three team members, who are students with a record of their own: Pyae Sone `67111336`, Nang Ying Noom Lao `67111378` and Myat Hsu Hnin `68111423`.
The login page asks for a username and a password. The sample data holds thirteen students, all with the same password. Eight of them are invented only for the staff pages. Each of the three team members owes the tuition and has their own grades, loan and booking. To put all sample data back to its start, send `POST /api/demo/reset` (for example `curl -X POST localhost:8000/api/demo/reset`).

## The assistant

Without a key, the assistant answers with fixed rules. With a key, a busy model falls back to the same rules and the chat shows a short "basic mode" note. To use a live model:

1. Make a free key at https://openrouter.ai/keys . The free tier allows 20 requests a minute and 50 a day for one account.
2. Copy `backend/.env.example` to `backend/.env` and write the key in it.
3. Test free models with the real tools: `cd backend && uv run python scripts/model_check.py --list`, then `--models a:free,b:free`. This uses 5 requests for each model.
4. Write the best model in `.env` and restart the backend.

`THALES_ASSISTANT_MODE=auto` tries the live model and uses a scripted answer when the model is busy. The answer carries the label, so nobody is misled.
The code decides every write. The model proposes a change, and the change runs only when the next message of the user is a yes.

The live brain is a LangGraph graph (`backend/thales/agent.py`): a supervisor node asks the model on OpenRouter, a validator node cleans the tool arguments, and the engine runs the tool. The model sees only the tools of the role of the user. One message costs one model call. When the model is busy, the key is wrong or the daily cap (`THALES_MODEL_DAILY_CAP`, default 40) is reached, a scripted answer is used and labelled.

The assistant also answers rule questions from the Student Handbook (`backend/thales/handbook.py`) and names the section. It also submits document requests, and staff move each request through its states from the queue.

The portal also shows the timetable and grades (`academics.py`) and library loans with renewal and a catalogue search (`library.py`). The student can ask the assistant the same things, and a renewal in the chat asks for a yes.

Under My bookings, New booking shows every room and time of a day, so a student can also book without the chat. The same rules apply.

## LINE and Telegram

Chatwoot (self-hosted) owns the LINE and Telegram accounts and calls our webhook `POST /api/channels/chatwoot?token=...` for every new message. The same assistant answers, and Chatwoot sends the plain text back, so all channels share one chat history with the web chat.
A student links a chat account with a one-time code: Profile, Get a code, then send `link 123456` to the bot. Staff replies and fee reminders also reach the linked channel. The settings are in `backend/.env.example`. Without them the channels are off and the rest works as before.

## Run it as a container

`app/Dockerfile` builds the website and the API into one image that listens on port 8000. Mount a volume on `/data`, which holds the database and the uploaded photos. On a public address set `THALES_ALLOW_RESET=false`.
The model has a daily cap (`THALES_MODEL_DAILY_CAP`, default 40), so a stranger cannot use up the free quota. Above it a scripted answer is used.

## Evaluation

The set in `backend/eval` has 100 labelled messages (the correct tool for each, 78 student and 22 staff) and 50 handbook questions (the correct section, or none for the 6 questions without a rule). Run it from `app/backend`:

```bash
uv run python scripts/eval.py --brain scripted                      # all 150 items, free
uv run python scripts/eval.py --brain live --set routing --sample 30   # a stratified sample, 30 model calls
```

A live run keeps every model answer in `eval/cache`, so a re-run costs nothing, and it stops at `--max-calls` (default 45) to respect the free quota of 50 requests a day. A bigger sample with the same seed contains the smaller one, so a second day adds to the first. Reports are written to `eval/results`.
Targets: 90 percent correct routing and 80 percent correct handbook answers with the right section. Results of 13 December 2026: scripted brain, 79 percent routing and 64 percent handbook (end to end); on the same 30 messages the scripted brain scores 77 percent and the live model 80 percent. The assistant was not changed to fit the set.
Limits: one message each, so choosing a room from a list (`propose_booking`) is not covered. The labels were written by the developer with Claude Code, and a second person has not confirmed them.

## Before a demonstration

Run `app/reset-demo.sh`. It puts the sample data and the demo clock back to Tuesday 15 December 2026, 09:00, and it keeps the LINE and Telegram links. On a laptop `POST /api/demo/reset` does the same.
A public server refuses a reset unless the call carries the secret of the server. Set `THALES_RESET_KEY` in the settings of the app, and write the same value and `THALES_URL` in `~/Desktop/thales-secrets.env`, which the script reads. The script never prints the key.
In the portal, a notification opens the page that it is about. The chat has a New chat button and quick questions, and staff see an alert when a payment slip arrives.

## The three journeys

| Journey | Steps |
|---|---|
| S4 book a study room | Sign in as Wai Yan Lynn, open Ask assistant, write "I need a study room for my group on Thursday afternoon", answer "6 people", pick a room, write yes. Open My bookings. Cancel the booking. |
| S1 payment slip | As Wai Yan Lynn, attach the sample payment slip in the chat and send it. As Sarah K., open Conversations, take over and reply. Click Record payment beside the slip and confirm, or release the chat and write "Wai Yan Lynn, ID 67111411, paid this semester's fee. Update the database." in Ask the assistant, then yes. Wai Yan Lynn sees Paid on Fees. |
| T2 fee reminder | As Sarah K., ask "How many students have not paid the tuition fee yet?", then "Send them a reminder.", then yes. The four students who did not pay see the reminder in Notifications and in the chat, for example Wai Yan Lynn and John. |

## Tests

```bash
cd app/backend && uv run pytest                 # rules, tools, the three journeys, the live brain with a fake model
cd app/frontend && npx vitest run               # component tests
cd app/frontend && npx playwright test          # the journeys in a real browser, on other ports and a fresh database
```

## Folders

| Folder | Content |
|---|---|
| `backend/thales` | The API: `db.py` (schema and sample data), `tools.py` (the tools of the agents), `brains.py` (scripted and live), `engine.py` (one chat turn), `routes_*.py` |
| `frontend/src` | `pages` (the views), `components` (shared parts, chat, shells), `lib` (api, auth, theme, types), `index.css` (design tokens from Figma) |

## Known limits

- The full design has one supervisor and four agents. The prototype has one LangGraph supervisor, and each agent is a group of tools that the supervisor chooses from in one model call.
- The handbook search matches keywords. The full design uses vector search over real documents.
- LINE and Telegram work through Chatwoot only when a Chatwoot server is connected. A staff member answers a slip photo from the staff console, and the reply goes back to the channel. Staff cannot yet answer in the Chatwoot screen and have our records follow.
- The sign-in is a mock. There is no Keycloak, and the demo password is shared.
- Not built: instructor and administrator views. The staff console is made for desktop and tablet.

## One history in every chat

A message in the web chat, in LINE or in Telegram is also shown in the other linked chats, as "You, on LINE: ..." followed by the answer. A reply of a staff member goes to every linked chat. While staff own a chat, a user of LINE or Telegram gets one line that says why the assistant is silent. Each mirrored message is one more outgoing message in Chatwoot, so it counts toward the push limit of the LINE account.
