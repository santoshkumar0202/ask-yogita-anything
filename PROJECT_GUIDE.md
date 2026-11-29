# 📖 Ask Yogita Anything — Complete Project Guide

> **This document is the single source of truth for this project.**
> If you're a student picking this up, read it top-to-bottom once. If you're
> an interviewer, this covers the architecture, design decisions, and
> every "why" behind the code.

---

## 📑 Table of Contents

1. [What is this project?](#1-what-is-this-project)
2. [Why this project?](#2-why-this-project)
3. [Feature checklist](#3-feature-checklist)
4. [Tech stack — and why each choice](#4-tech-stack--and-why-each-choice)
5. [How to run it locally](#5-how-to-run-it-locally)
6. [How to explore the code (guided study)](#6-how-to-explore-the-code-guided-study)
7. [Architecture overview](#7-architecture-overview)
8. [The database models explained](#8-the-database-models-explained)
9. [⭐ The anonymity guarantee — the star feature](#9--the-anonymity-guarantee--the-star-feature)
10. [The development journey (chronological)](#10-the-development-journey-chronological)
11. [Key design decisions (viva prep)](#11-key-design-decisions-viva-prep)
12. [Testing strategy](#12-testing-strategy)
13. [Interview Q&A cheat sheet](#13-interview-qa-cheat-sheet)
14. [Extension ideas (for extra credit)](#14-extension-ideas-for-extra-credit)
15. [Troubleshooting](#15-troubleshooting)

---

## 1. What is this project?

**Ask Yogita Anything** is an anonymous Q&A board — a public link that anyone
can use to send you a message, without knowing who sent it. You (the owner)
review every message before it appears on your public wall.

In one sentence: **"A link that collects anonymous questions, with an inbox for the owner to approve or reject them."**

It's built with **Django 5.2 + MySQL 8.x** and runs locally in **4 commands**.
No Docker, no Node.js, no Redis, no external services.

---

## 2. Why this project?

Most Django student projects are CRUD apps with a login page — a blog, a
to-do list, an inventory system. They work, but they don't *teach* anything
interesting, because everything is straightforward.

This project is different: it has **one genuinely hard problem** at its
center — **how do you prove anonymity in a database that has to remember
who sent what?** Every design decision flows from solving that problem well.

The result is a project that:

- Has a **real, defensible answer** to "why did you build it this way?"
- Demonstrates **privacy-by-design**, a concept increasingly valued in industry
- Handles **race conditions** correctly (a topic most students never touch)
- Teaches the difference between "it works" and "it's designed correctly"

---

## 3. Feature checklist

### Core (implemented)
- [x] **Signup / login / logout** with Django's built-in `auth`
- [x] **Auto-profile creation** for every user (via signal)
- [x] **Public wall** at `/u/<username>` — shows only approved messages
- [x] **Anonymous ask form** — logged-in users can send one message per recipient per day
- [x] **Owner inbox** — sees pending / approved / rejected in tabs
- [x] **Approve / reject** — one-click moderation, POST-only
- [x] **Rate limiting** — enforced at the DB level, not just in Python
- [x] **Ownership enforcement** — you can only moderate your own messages
- [x] **Demo seed script** — `python manage.py seed` populates 5 users + 9 messages
- [x] **Navbar badge** — live count of pending messages
- [x] **34 automated tests** covering all of the above

### Deliberately NOT implemented (and why)
- ❌ **Images / GIFs in messages** — adds file storage complexity; breaks the clean DB story
- ❌ **Real-time push** — would need WebSockets / Channels / Redis; out of scope
- ❌ **Email notifications** — SMTP config varies by student machine; not worth the setup friction
- ❌ **Reply threads** — turns 1 model into 3; distracts from the anonymity story
- ❌ **Content filtering (profanity)** — requires word lists + tuning; distracts from core design
- ❌ **OAuth / social login** — Django's built-in auth is enough; no external service

> **Saying no is part of good design.** All 6 are easy to add later — see
> [Extension ideas](#14-extension-ideas-for-extra-credit).

---

## 4. Tech stack — and why each choice

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3.11+ | Your training stack |
| Framework | **Django 5.2 LTS** | Long-term support till 2028; batteries-included; the ideal teaching framework |
| Database | **MySQL 8.x** | Your training stack; the anonymity design is best explained in a relational DB |
| DB Driver | **PyMySQL** | Pure Python — no C compiler, works on every OS. `mysqlclient` (the usual choice) requires build tools and *fails on ~30% of student Windows machines* |
| Config | **python-dotenv** | `.env` file → one file to edit, zero hardcoded secrets |
| Templating | **Django Templates** | Server-rendered — matches your skill level; no React/Vue |
| Styling | **Bootstrap 5.3** (CDN) | No build step; you've trained on it |
| Icons | **Bootstrap Icons 1.11** (CDN) | Instant visual polish |
| Charts | **Chart.js** (CDN) | Only used in optional extensions; skipped in core |

### Deliberately NOT used

| Not used | Reason |
|---|---|
| Django REST Framework | Overkill — this is a server-rendered app |
| Celery / Redis | No background jobs needed |
| Node / npm / Webpack | All assets via CDN — zero build step |
| Docker | Adds a whole new failure surface for beginners |
| `mysqlclient` | Needs `libmysqlclient-dev` on Linux, MSVC on Windows — a support nightmare |

---

## 5. How to run it locally

**Prerequisites:** Python 3.11+ and MySQL 8.x running locally.

### Step-by-step

```bash
# 1. Clone the repo
git clone https://github.com/YOUR-USERNAME/ask-yogita-anything.git
cd ask-yogita-anything

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\Activate.ps1          # Windows PowerShell
# source venv/bin/activate         # macOS / Linux

# 3. Install dependencies
python -m pip install -r requirements.txt

# 4. Configure credentials
copy .env.example .env             # Windows
# cp .env.example .env             # macOS / Linux
#    Then edit .env → set DB_USER and DB_PASSWORD

# 5. Create the database (once)
mysql -u root -p -e "CREATE DATABASE ask_yogita_anything CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 6. Migrate, seed, run
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Open **http://127.0.0.1:8000/** 🎉

### Demo credentials (created by `python manage.py seed`)

| Username | Password |
|----------|----------|
| `yogita` | `DemoPass123!` |
| `rahul`  | `DemoPass123!` |
| `priya`  | `DemoPass123!` |
| `arjun`  | `DemoPass123!` |
| `neha`   | `DemoPass123!` |

> **Superuser (admin):** create with `python manage.py createsuperuser`, then visit `/admin/`.

### What to try in the first 2 minutes

1. Visit `/u/yogita/` → see her public wall with 4 approved messages
2. Log in as `rahul` → try to send a message to `yogita`
3. Log in as `yogita` → navbar shows **Inbox (3)** with a red badge
4. Click Inbox → approve a message → it appears on the public wall

---

## 6. How to explore the code (guided study)

Read in this order. Each file depends on the previous one — you won't get lost.

### 🔹 Phase 1 — Understand the data model (30 min)
1. `accounts/models.py` — the `Profile` model
2. `board/models.py` — `Message`, `SendLog`, `Report`
3. **Draw the ER diagram on paper** from those two files. Compare with §8.

### 🔹 Phase 2 — Understand how the DB gets populated (15 min)
4. `accounts/models.py` — the `post_save` signal
5. `board/management/commands/seed.py` — how demo data is created
6. Run `python manage.py seed --fresh` — watch it work

### 🔹 Phase 3 — Understand the request flow (45 min)
7. `config/urls.py` — the URL router
8. `board/urls.py` + `accounts/urls.py` — routes
9. `board/views.py` — read `profile_detail` first, then `send_message` (the most interesting view)
10. `accounts/views.py` — signup / login / logout

### 🔹 Phase 4 — Understand the templates (30 min)
11. `templates/base.html` — the shared layout (navbar, footer, flash messages)
12. `templates/board/profile.html` — public wall
13. `templates/board/ask.html` — the anonymous form
14. `templates/board/inbox.html` — the moderation dashboard

### 🔹 Phase 5 — Understand the tests (30 min)
15. `board/tests.py` — read `AnonymityDesignTests` first (2 tests, the most important ones)
16. Then `SendMessageTests` — read all 7
17. Then `accounts/tests.py`

### 🔹 Phase 6 — The whole picture (15 min)
18. Re-read §9 (The anonymity guarantee) below — everything clicks now

**Total: ~2.5 hours of focused reading.** After that, you can modify any file with confidence.

---

## 7. Architecture overview

```
Browser (HTML + Bootstrap + vanilla JS)
        │
        ▼ HTTP
┌─────────────────────────────────────────┐
│  Django 5.2                              │
│                                          │
│  URL Router → Views → ORM → MySQL         │
│                ↑                         │
│           Templates                      │
│                                          │
│  Two apps:                               │
│    accounts/  → identity (Profile)       │
│    board/     → content (Message, etc.)  │
└─────────────────────────────────────────┘
        │ PyMySQL (pure Python)
        ▼
┌─────────────────────────────────────────┐
│  MySQL 8.x (utf8mb4)                     │
└─────────────────────────────────────────┘
```

**Why two apps (`accounts` vs `board`)?**
Identity and content are separate concerns. If authentication changes
(e.g., swapping to OAuth), only `accounts` needs touching. The anonymization
logic in `board` stays untouched. This is real separation of concerns, not
overkill — you'll defend this in any interview.

**Request flow for `/u/yogita/`:**

```
1. Browser sends GET /u/yogita/
2. config/urls.py matches "" → includes board/urls.py
3. board/urls.py matches "u/<slug>/" → board.views.profile_detail
4. View queries:
     Profile.objects.select_related("user").get(slug="yogita")
     Message.objects.filter(recipient=..., status="approved")
5. View renders templates/board/profile.html with 4 context variables
6. Response is sent back as HTML
```

---

## 8. The database models explained

Four models, two enums. That's it.

### `accounts.Profile`

| Field | Type | Notes |
|---|---|---|
| `user` | OneToOne(User) | Links to Django's built-in User |
| `slug` | SlugField(unique) | Public URL: `/u/<slug>` |
| `display_name` | CharField(60) | Shown on the public page |
| `bio` | TextField(280) | Short "about me" |
| `allow_messages` | BooleanField | Owner can pause incoming messages |
| `created_at` | DateTimeField | Signup date |

**Auto-created via signal** (in the same file):
```python
@receiver(post_save, sender=User)
def create_profile_for_new_user(sender, instance, created, **kwargs):
    if created:
        ...
```

This means `python manage.py createsuperuser` also creates a Profile automatically. Nice property.

### `board.Message`

| Field | Type | Notes |
|---|---|---|
| `recipient` | FK(Profile) | Whose wall it appears on |
| `body` | TextField(500) | The message text |
| `status` | CharField enum | `pending` / `approved` / `rejected` |
| `created_at` | DateTimeField | Sort key |

**⚠️ There is NO `sender` field.** This is the entire point. See §9.

### `board.SendLog`

| Field | Type | Notes |
|---|---|---|
| `sender` | FK(User) | Who sent (for rate limiting) |
| `recipient` | FK(Profile) | To whom |
| `date` | DateField | Calendar day (for per-day limit) |
| `created_at` | DateTimeField | Precise timestamp |

**Constraint:** `UNIQUE(sender, recipient, date)` — one send per person per day.

**⚠️ There is NO `message_id` field.** This is deliberate. If SendLog pointed at Message, an admin could join them and unmask senders. See §9.

### `board.Report`

| Field | Type | Notes |
|---|---|---|
| `message` | FK(Message) | The flagged message |
| `reporter` | FK(User) | Who flagged it |
| `reason` | CharField enum | harassment / spam / inappropriate / other |
| `note` | TextField(200, blank) | Optional comment |
| `resolved` | BooleanField | Admin workflow flag |

**Constraint:** `UNIQUE(message, reporter)` — one report per person per message.

### Enums and state machine

```
Message.status:
    pending → approved   (owner clicks Approve)
            → rejected   (owner clicks Reject)
```

`pending` is the only initial state. `rejected` is terminal. This is drawn in
the [`board/models.py`](board/models.py) docstrings.

---

## 9. ⭐ The anonymity guarantee — the star feature

This is the part that makes the project **defensible in any interview**.

### The problem

You want to let anyone send a message without knowing who sent it. But you
**also** want to rate-limit spam. A naive design would be:

```python
class Message(models.Model):
    sender = FK(User)      # ⚠️ KNOWS WHO SENT IT
    recipient = FK(Profile)
    body = TextField()
```

This looks fine — just hide `sender` in the UI! But:

- An admin doing `SELECT *` sees it
- A database backup leaks it
- A compromised admin account exposes it
- The privacy is a **promise**, not a **guarantee**

### The solution

Split the two concerns into **two parallel tables that never touch**:

```
┌─────────────────────┐                     ┌──────────────────────┐
│   auth.User         │                     │  board.Message       │
│   (the sender)      │                     │  (the content)       │
└──────────┬──────────┘                     └──────────┬───────────┘
           │ FK: sender_id                             │ FK: recipient_id
           │                                           │ ⚠ NO sender_id
           ▼                                           ▼
┌─────────────────────┐                     ┌──────────────────────┐
│  board.SendLog      │                     │  accounts.Profile    │
│  (rate-limit ledger)│                     │  (the recipient)     │
└─────────────────────┘                     └──────────────────────┘
```

- **`SendLog`** knows **who sent** → used only for rate limiting
- **`Message`** knows **what was sent** → shown on the wall
- **There is no FK between them**

This is **anonymity as a schema guarantee**, not a promise. No ORM query, no
admin join, no SQL injection can reconstruct "who sent this specific message"
because the link **doesn't exist in the data model**.

### How this is enforced in code

The view (`board/views.py::send_message`) does this in one transaction:

```python
with transaction.atomic():
    Message.objects.create(recipient=profile, body=...)    # no sender
    SendLog.objects.create(sender=request.user, recipient=profile, ...)  # no message
```

If either fails (e.g., rate-limit constraint), both roll back. No half-written data.

### How it's enforced in tests

`board/tests.py::AnonymityDesignTests`:

```python
def test_message_has_no_sender_field(self):
    field_names = [f.name for f in Message._meta.get_fields()]
    self.assertNotIn("sender", field_names)
    self.assertNotIn("sender_id", field_names)

def test_sendlog_has_no_message_pointer(self):
    field_names = [f.name for f in SendLog._meta.get_fields()]
    self.assertNotIn("message", field_names)
    self.assertNotIn("message_id", field_names)
```

If anyone ever adds a `sender` field to `Message`, or a `message_id` to
`SendLog`, these two tests **fail loudly**. The design is protected by code.

### The trade-off (be honest about this)

- ✅ **Pro:** Anonymity is structural, not promised
- ⚠️ **Con:** You can't do "show me all messages from user X" — because that
  information doesn't exist. This is a **feature**, not a bug, but it means
  some analytics (e.g., "top senders") are impossible.
- ⚠️ **Con:** Rate limiting is per-day per-recipient, not per-message — so a
  spammer can still send 1 message per day. For a campus Q&A board, that's fine.

---

## 10. The development journey (chronological)

Here's how the project was built, step by step. Useful if you want to rebuild
it from scratch or understand the order of operations.

| Step | What was built | Key files |
|---|---|---|
| 1 | Project scaffold + MySQL connection via PyMySQL | `config/settings.py`, `config/__init__.py`, `.env` |
| 2 | Models (`Profile`, `Message`, `SendLog`, `Report`) + migrations | `accounts/models.py`, `board/models.py` |
| 3 | Templates: base layout + home page | `templates/base.html`, `templates/home.html` |
| 4 | Authentication (signup / login / logout) | `accounts/views.py`, `accounts/forms.py`, `accounts/urls.py` |
| 5 | Public profile + anonymous ask form | `board/views.py::profile_detail`, `send_message` |
| 6 | Owner inbox: approve / reject + navbar badge | `board/views.py::inbox`, `board/context_processors.py` |
| 7 | Seed script (`python manage.py seed`) | `board/management/commands/seed.py` |
| 8 | README, `.gitignore`, git init, GitHub push | `README.md`, `.gitignore` |
| 9 | Clean-clone verification (Step 9 — you are here) | (empty) |

### Why this order?

- **Models first** — everything else depends on the data model. You can't build views before models exist.
- **Templates before views** — lets you build the views with real templates to render into.
- **Auth before content** — you need users before they can send messages.
- **Seed script at the end** — because it needs the full model set to populate them.

---

## 11. Key design decisions (viva prep)

Q&A pairs an interviewer will likely ask, with the answers baked into the code.

### On anonymity

**Q: How do you guarantee anonymity?**
A: The `Message` model has no `sender` field. Rate-limiting is done via a separate `SendLog` table that has a sender but no message pointer. The two tables are **parallel, not linked** — so no query can join "who sent" to "what was sent."

**Q: What if a hacker gets DB access?**
A: They can see the rate-limit ledger (who sent to whom, on what day) and the messages (recipients only). They **cannot** link a specific message to a sender. This is the strongest form of anonymity a relational database can offer.

**Q: Why not just hash the sender IP?**
A: Because on shared campus Wi-Fi, IPs don't identify individuals anyway — so it's useless for rate limiting. And IP hashing still narrows identity. We use the logged-in user as the rate-limit key, not the IP.

### On rate limiting

**Q: What stops a user from spamming?**
A: `SendLog` has a `UNIQUE(sender, recipient, date)` constraint. The database enforces it, not Python code. Even under race conditions (two browser tabs submitting simultaneously), only one row can be created.

**Q: Why not `if (already_sent): return` in the view?**
A: Because two simultaneous requests both pass the `if` check before either writes. Only a **database constraint** is atomic. This is why we use `UniqueConstraint`, not `exists()`.

### On moderation

**Q: Can User A approve User B's messages?**
A: No. The view uses `get_object_or_404(Message, id=..., recipient=request.user.profile)`. The ownership check is **in the query**, not in an `if` statement. If A tries to approve B's message ID, it returns 404.

**Q: Why POST-only for approve/reject?**
A: GET would allow CSRF — an `<img src="/inbox/42/approve/">` on a malicious site could approve on behalf of a logged-in user. `@require_POST` + CSRF token prevent this. Django 5 enforces this on logout too.

### On architecture

**Q: Why two apps (accounts vs board)?**
A: Separation of concerns. Identity and content are independent concerns. If auth changes, `board` doesn't need to change.

**Q: Why server-side rendering instead of React?**
A: Simpler for the skill level, and it means no build step — `git clone → runserver` works in 4 commands. A React SPA would need Node, npm, build config — multiplying the failure surface.

**Q: Why PyMySQL instead of mysqlclient?**
A: `mysqlclient` requires a C compiler and MySQL dev headers, which fail on many Windows machines. PyMySQL is pure Python — works everywhere. The two-line shim in `config/__init__.py` makes it transparent.

### On testing

**Q: How do you know it works?**
A: 34 automated tests, all passing. `python manage.py test` verifies every feature, including the anonymity guarantee (which is a *testable property*, not just a claim).

**Q: What's the most important test?**
A: `test_message_has_no_sender_field`. It asserts the schema property that defines the entire project. If a future developer adds a sender field, this test catches it immediately.

---

## 12. Testing strategy

**34 tests, split across two files.**

### `accounts/tests.py` (10 tests)

| Class | Tests | What it proves |
|---|---|---|
| `ProfileSignalTests` | 2 | Every User gets a Profile; slug collisions handled |
| `SignupTests` | 3 | Signup flow works; duplicate username rejected |
| `LoginTests` | 3 | Login works; wrong password rejected |
| `LogoutTests` | 2 | Logout is POST-only (CSRF safety) |

### `board/tests.py` (24 tests)

| Class | Tests | What it proves |
|---|---|---|
| `HomePageTests` | 1 | Home page renders |
| `ProfilePageTests` | 3 | Public wall works; 404 for unknown; only approved visible |
| `AnonymityDesignTests` | 2 | ⭐ **Anonymity schema guarantee** |
| `SendMessageTests` | 7 | Full send flow; login required; self-block; rate limit; empty body |
| `RateLimitConstraintTests` | 1 | DB constraint fires on duplicate |
| `ModerationFlowTests` | 2 | Approve → visible; reject → hidden |
| `ReportTests` | 1 | Can't spam-report same message |
| `InboxTests` | 7 | Inbox views; ownership; POST-only; badge count |

### How to run

```bash
python manage.py test                              # all tests
python manage.py test board                        # one app
python manage.py test board.tests.AnonymityDesignTests   # one class
python manage.py test -v 2                         # verbose (see each test name)
```

### Note on the test database

Tests run against a **separate throwaway database** (`test_ask_yogita_anything`).
It's created automatically, tests run in it, and it's **destroyed automatically**.
Your real data is untouched.

---

## 13. Interview Q&A cheat sheet

Condensed answers for quick reference.

| Question | Answer |
|---|---|
| **What is this project?** | Anonymous Q&A board — public link + owner moderation inbox. |
| **What's unique about it?** | Anonymity is a **schema guarantee**, not a code promise. |
| **How does anonymity work?** | `Message` has no sender field. `SendLog` has sender but no message pointer. Two parallel tables, no FK between them. |
| **How do you enforce rate limits?** | `UNIQUE(sender, recipient, date)` constraint on `SendLog`. DB-enforced, race-safe. |
| **How do you enforce ownership?** | Ownership filter is in the query (`get_object_or_404(..., recipient=request.user.profile)`), returning 404 for non-owners. |
| **Why POST-only approve/reject?** | Prevents CSRF via GET requests. |
| **Why two apps?** | Separation of concerns — identity vs. content. |
| **Why PyMySQL?** | Pure Python — no C compiler, works everywhere. |
| **Why no React?** | Server-rendered is simpler; no build step; matches skill level. |
| **How do you prove it works?** | 34 automated tests, including `test_message_has_no_sender_field`. |
| **What would you add next?** | Image attachments, reply threads, notifications — but only if the anonymity story stays intact. |
| **What trade-off did you make?** | Can't show "all messages from user X" — but that's the point. Anonymity is structural. |

---

## 14. Extension ideas (for extra credit)

Ranked by effort:

### Easy (1–2 hours)
- **Profile edit page** — change `display_name`, `bio`, `allow_messages`
- **Paginate the wall** — Django's `Paginator`, shows 20 per page
- **"Copy link" button** on the profile page (basic JS — already partly implemented)
- **Search your inbox** — filter pending messages by keyword

### Medium (3–6 hours)
- **Image attachments** — add `Pillow` to `requirements.txt`, add `ImageField`, serve via `MEDIA_ROOT`
- **Reply threads** — add `parent` FK to `Message` (self-referential)
- **Report a message** — you have the model; add the view + template + admin queue
- **Email notifications** — `django.core.mail.backends.console` for dev; SMTP for prod
- **Charts on owner dashboard** — Chart.js bar chart of messages per day (you have the data in `SendLog`)

### Hard (8+ hours)
- **Real-time updates** — Django Channels + Redis (big architectural change)
- **Rate limit by IP** — requires middleware and IP hashing
- **Profanity filter** — post-save signal + word list
- **Export inbox as CSV** — Django's `csv` module + `HttpResponse`

**Rule of thumb:** Any extension must **not break the anonymity guarantee.**
If it requires joining `SendLog` to `Message`, it doesn't belong in this project.

---

## 15. Troubleshooting

### `pip: command not found` or "blocked by Device Guard"
Use `python -m pip` instead of `pip`. The `.exe` may be blocked by Windows security policy — `python -m pip` uses the signed `python.exe` and works.

### `mysql: command not found`
MySQL's `bin` folder isn't in PATH. Add it, or use the full path: `"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p`

### `Unknown command: 'seed'`
Missing `__init__.py` files. Verify:
- `board/management/__init__.py` exists
- `board/management/commands/__init__.py` exists
- `board/management/commands/seed.py` exists

### Emoji show as `????`
Database charset is wrong. Recreate with:
```sql
CREATE DATABASE ask_yogita_anything CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### `dubious ownership in repository`
Git doesn't trust the folder owner. Run:
```bash
git config --global --add safe.directory <full-path-to-project>
```

### `TemplateDoesNotExist: board/profile.html`
Templates must be at **project-level** `templates/board/`, not inside the `board/` app.
Check with `dir templates\board`.

### Tests fail with DB connection error
`.env` `DB_NAME` doesn't match a real MySQL database. Check with `SHOW DATABASES;` in MySQL.

---

## 📜 License

MIT — free to use, learn from, and remix for your own learning.

---

## 🙏 Credits

Built as an academic Django + MySQL project demonstrating:

- **Privacy-by-design** through schema separation
- **Race-condition safety** via DB constraints (`UniqueConstraint`, `transaction.atomic`)
- **Server-side ownership enforcement** in queries, not in `if` statements
- **Test-driven verification** of a non-obvious design property

For students picking this up: **read section 9 twice.** Everything else follows from it.