# Ask Yogita Anything

> A **privacy-by-design** anonymous Q&A board built with Django 5.2 + MySQL.
> Share your public link, receive anonymous messages, approve what you like.

![Django](https://img.shields.io/badge/Django-5.2-success)
![MySQL](https://img.shields.io/badge/MySQL-8.x-blue)
![Python](https://img.shields.io/badge/Python-3.11%2B-yellow)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

---
> 🆕 **New to Django?** Don't use the quick start below — use the
> **[step-by-step guide (RUN_LOCALLY.md)](RUN_LOCALLY.md)** instead.
> It assumes nothing and covers every error you're likely to hit.

---

## 🚀 Quick Start (4 commands)

**Prerequisites:** Python 3.11+ and MySQL 8.x running locally.

```bash
# 1. Install dependencies
python -m pip install -r requirements.txt

# 2. Configure credentials
cp .env.example .env        # Windows: copy .env.example .env
#    Then edit .env → set DB_USER and DB_PASSWORD

# 3. Create the database (once)
mysql -u root -p -e "CREATE DATABASE ask_yogita_anything CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 4. Migrate, seed, run
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Open **http://127.0.0.1:8000/** 🎉

**Demo credentials** (created by `python manage.py seed`):

| Username | Password |
|----------|----------|
| `yogita` | `DemoPass123!` |
| `rahul` | `DemoPass123!` |
| `priya` | `DemoPass123!` |
| `arjun` | `DemoPass123!` |
| `neha` | `DemoPass123!` |

> Create a superuser with `python manage.py createsuperuser` to access `/admin/`.

---

## 🎯 What it does

A public "ask me anything" board where:

1. **Every user gets a public link** — `/u/<username>`
2. **Anyone logged in can send an anonymous message** to that link
3. **The owner approves or rejects** each message before it appears
4. **The sender's identity is never stored** with the message — not even the admin can link them

---

## 🔐 How anonymity works (the design)

This is the **core intellectual feature** of the project. Anonymity isn't a promise — it's a **schema guarantee**.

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

   ◀──── knows WHO sent ───▶                  ◀─── knows WHO RECEIVED ──▶
        NOT the content                            NOT who sent
        one row per send/day                       N rows per recipient
```

**No FK exists between `SendLog` and `Message`.** Therefore no ORM query, no admin join, no SQL injection can reconstruct "who sent this specific message."

This is enforced **structurally**, not by convention. The test `board.tests.AnonymityDesignTests.test_message_has_no_sender_field` will **fail loudly** if anyone ever adds a sender field.

---

## 🏗️ Tech Stack

| Layer | Choice |
|---|---|
| Framework | Django 5.2 LTS |
| Database | MySQL 8.x (utf8mb4) |
| DB Driver | PyMySQL (pure Python — no compiler needed) |
| Frontend | Bootstrap 5.3 (CDN) + vanilla JS |
| Auth | Django's built-in `auth` |
| Charts (optional) | Chart.js (CDN) |

No Node.js, no Docker, no Redis, no Celery. Clone-and-run in 4 commands.

---

## 📁 Project Structure

```
ask-yogita-anything/
├── config/                    Django project (settings, urls)
├── accounts/                  Identity layer
│   ├── models.py              Profile
│   ├── views.py               signup / login / logout
│   └── tests.py               11 tests
├── board/                     Content layer
│   ├── models.py              Message, SendLog, Report
│   ├── views.py               home, profile, ask, inbox, approve, reject
│   ├── management/commands/
│   │   └── seed.py            Demo data
│   └── tests.py               23 tests
├── templates/                 All HTML (base + per-app)
├── static/css/site.css
├── requirements.txt
├── .env.example
└── README.md
```

**Why two apps?** Identity (`accounts`) and content (`board`) are separate concerns. If authentication changes, only `accounts` needs to change — the anonymization logic in `board` is untouched.

---

## 🧪 Testing

```bash
python manage.py test
```

**34 tests** covering:

- **Anonymity** — proves `Message` has no sender field, `SendLog` has no message pointer
- **Rate limit** — proves one message per day per recipient, enforced at DB level
- **Moderation** — approve/reject change status and wall visibility
- **Ownership** — users can't moderate each other's messages
- **Auth** — signup, login, POST-only logout
- **Templates** — home/profile render without errors

Run a single class:

```bash
python manage.py test board.tests.AnonymityDesignTests
```

---

## 🔧 Common issues

| Issue | Fix |
|---|---|
| `pip` blocked by Device Guard | Use `python -m pip install -r requirements.txt` |
| `mysql` command not found | Add MySQL's `bin` folder to PATH, then restart terminal |
| Emoji show as `????` in DB | Database charset must be `utf8mb4` (see Quick Start step 3) |
| `Unknown command: 'seed'` | Confirm `board/management/__init__.py` and `board/management/commands/__init__.py` exist |

---

## 📜 License

MIT — free to use, learn from, and remix for your own learning.

---

## 🙏 Credits

Built as an academic Django + MySQL project demonstrating:

- Server-rendered Django (no JS framework)
- Privacy-by-design through schema separation
- Race-condition safety via DB constraints (`UniqueConstraint`, `transaction.atomic`)
- Server-side ownership enforcement (`get_object_or_404(..., recipient=request.user.profile)`)