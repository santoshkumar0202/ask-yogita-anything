# 🚀 How to Run "Ask Yogita Anything" Locally

> **This guide is written for students who have never deployed a Django project before.**
> Follow it top to bottom. Don't skip steps. If something errors, jump to the
> **Common Errors** section at the bottom — I've listed every error you're likely to see.

---

## 📋 What you need before starting

| Requirement | How to check | How to get it |
|---|---|---|
| **Python 3.11 or newer** | `python --version` in terminal | [python.org/downloads](https://www.python.org/downloads/) |
| **MySQL 8.x** | `mysql --version` in terminal | [dev.mysql.com/downloads](https://dev.mysql.com/downloads/installer/) |
| **Git** | `git --version` in terminal | [git-scm.com](https://git-scm.com/downloads) |
| **A code editor** | — | [VS Code](https://code.visualstudio.com/) (free, recommended) |
| **An internet connection** | — | Needed for `pip install` and CDN assets (Bootstrap, etc.) |

**You do NOT need:** Node.js, npm, Docker, React, or any frontend build tools. Everything is included.

> ⚠️ **Windows users:** the exact commands are written for **cmd** (Command Prompt).
> If you're on **PowerShell**, most commands work identically. **macOS/Linux** users — I've noted the differences where they matter.

---

## ⚡ TL;DR — The 4-command version

If you're confident with a terminal, here's the short version:

```bash
git clone https://github.com/YOUR-USERNAME/ask-yogita-anything.git
cd ask-yogita-anything
python -m venv venv && venv\Scripts\activate
copy .env.example .env
# (edit .env — set DB_USER and DB_PASSWORD)
mysql -u root -p -e "CREATE DATABASE ask_yogita_anything CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
python -m pip install -r requirements.txt
python manage.py migrate && python manage.py seed && python manage.py runserver
```

Open **http://127.0.0.1:8000/**. Done. 🎉

**If anything fails — use the detailed guide below.** The 4-command version
assumes nothing goes wrong. The detailed guide is what you'll actually need if you're new.

---

# 📖 Detailed Step-by-Step Guide

## Step 1 — Check your tools are installed

Open **Command Prompt** (press `Windows key`, type `cmd`, press Enter).
Run each of these:

```cmd
python --version
```

**Expected:** `Python 3.11.x` or higher.
**If not found:** Install from https://www.python.org/downloads/ — during install, **check "Add Python to PATH"**.

```cmd
mysql --version
```

**Expected:** `mysql  Ver 8.0.x` or similar.
**If not found:** See [Fix: `mysql` command not found](#error-mysql-command-not-found).

```cmd
git --version
```

**Expected:** `git version 2.x.x`.
**If not found:** Install from https://git-scm.com/downloads.

✅ **All three work?** Continue to Step 2.
❌ **Any missing?** Install it, **restart your terminal**, and re-run this step.

---

## Step 2 — Clone the repository

Navigate to a folder where you want the project. For example, `E:\workspace\`:

```cmd
cd E:\workspace
```

Clone the repo:

```cmd
git clone https://github.com/YOUR-USERNAME/ask-yogita-anything.git
```

> **Replace `YOUR-USERNAME` with the actual GitHub username.** Copy the URL directly from the GitHub "Clone" button if unsure.

Enter the folder:

```cmd
cd ask-yogita-anything
```

**Expected:** Prompt changes to `E:\workspace\ask-yogita-anything>`.

**Verify the files are there:**

```cmd
dir
```

You should see:
```
.env.example
.gitignore
README.md
PROJECT_GUIDE.md
RUN_LOCALLY.md
accounts\
board\
config\
manage.py
requirements.txt
static\
templates\
```

---

## Step 3 — Create a virtual environment

A virtual environment keeps this project's packages separate from your system Python. **Always do this** — it prevents version conflicts with other projects.

```cmd
python -m venv venv
```

**Nothing prints** — silence means success. A `venv\` folder now exists.

**Activate it:**

```cmd
venv\Scripts\activate
```

**Expected:** `(venv)` appears at the start of your prompt:

```
(venv) E:\workspace\ask-yogita-anything>
```

> **macOS / Linux users:** use `source venv/bin/activate` instead.

> ⚠️ **Every subsequent command in this guide should be run with `(venv)` active.**
> If you close the terminal, re-activate with `venv\Scripts\activate`.

---

## Step 4 — Create the `.env` file (your credentials)

The `.env` file stores your MySQL password. It's **not** in the repo (correctly — it's in `.gitignore`), so you create your own local copy.

**Copy the example file:**

```cmd
copy .env.example .env
```

**Now open `.env` in any text editor** (VS Code, Notepad, etc.):

```cmd
notepad .env
```

You'll see:

```env
SECRET_KEY=dev-only-secret-key-change-later
DEBUG=True
DB_NAME=ask_yogita_anything
DB_USER=root
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306
```

**Edit only the `DB_PASSWORD` line** — set it to **your MySQL root password**:

```env
DB_PASSWORD=your_actual_mysql_password
```

If your MySQL root has **no password** (some dev setups), leave it blank:
```env
DB_PASSWORD=
```

> 🔐 **Why this file exists:** It keeps your password out of the code. When you `git push`, `.env` is automatically ignored — so your password never reaches GitHub.

Save and close.

---

## Step 5 — Install the project's Python packages

**⚠️ Important — always use `python -m pip`, never just `pip`:**

```cmd
python -m pip install -r requirements.txt
```

**Expected output** (last line):
```
Successfully installed Django-5.2.x PyMySQL-1.1.x asgiref-x.x.x python-dotenv-1.0.x sqlparse-x.x.x tzdata-xxxx.x
```

**Takes 30–60 seconds.** This downloads Django, MySQL driver, and config libraries.

**Verify:**

```cmd
python -m django --version
```

**Expected:** `5.2.x` (e.g., `5.2.7`).

> 💡 **Why `python -m pip` instead of `pip`?** On Windows machines with strict security policies, `pip.exe` may be blocked by Device Guard. `python -m pip` uses `python.exe` directly — always works. **Use `python -m pip` for everything.**

---

## Step 6 — Create the MySQL database

Open MySQL:

```cmd
mysql -u root -p
```

Enter your MySQL password when prompted.

You'll see a `mysql>` prompt. Run:

```sql
CREATE DATABASE ask_yogita_anything
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

**Expected:** `Query OK, 1 row affected (0.01 sec)`

Verify it exists:

```sql
SHOW DATABASES;
```

You should see `ask_yogita_anything` in the list.

Exit MySQL:

```sql
exit;
```

> 💡 **What's `utf8mb4`?** It's the MySQL character set that supports **all Unicode, including emoji**. Without it, messages containing 📚 will break. This one line prevents 90% of "my emoji show as ???? " bugs.

> ⚠️ **If you get `ERROR 1007: Can't create database ... already exists`** — that means you already created it. That's fine — skip to Step 7. Or `DROP DATABASE ask_yogita_anything;` first, then re-create.

---

## Step 7 — Run database migrations

This creates all the tables in your database — both Django's built-in ones (users, sessions, admin) and this project's custom ones (profiles, messages, etc.).

```cmd
python manage.py migrate
```

**Expected output** (sample — order may vary slightly):

```
Operations to perform:
  Apply all migrations: accounts, admin, auth, board, contenttypes, sessions
Running migrations:
  Applying contenttypes.0001_initial... OK
  Applying auth.0001_initial... OK
  Applying accounts.0001_initial... OK
  Applying board.0001_initial... OK
  Applying admin.0001_initial... OK
  ...
  Applying sessions.0001_initial... OK
```

**Takes 5–10 seconds.** Dozens of `OK` lines = success.

**Verify tables exist:**

```cmd
mysql -u root -p -e "USE ask_yogita_anything; SHOW TABLES;"
```

You should see **~14 tables** including:
```
accounts_profile
auth_user
board_message
board_report
board_sendlog
django_migrations
...
```

---

## Step 8 — Load demo data

This populates the database with 5 demo users and 9 example messages — so the site is immediately interesting, not empty.

```cmd
python manage.py seed
```

**Expected output:**

```
  · user yogita (created)
  · user rahul (created)
  · user priya (created)
  · user arjun (created)
  · user neha (created)
  · created 9 messages (3 pending, 4 approved, 2 rejected)

✅ Seed complete
   Users:    5
   Messages: 9
   SendLogs: 9

Demo login credentials:
   password: DemoPass123!
   usernames: yogita, rahul, priya, arjun, neha

Try visiting:
   http://127.0.0.1:8000/u/yogita/
```

> 🔁 **This command is safe to run multiple times.** If the users already exist, it says `(exists)` and skips creating duplicates. To **wipe and re-seed** from scratch: `python manage.py seed --fresh`.

---

## Step 9 — Start the development server

```cmd
python manage.py runserver
```

**Expected output:**

```
Watching for file changes with StatReloader
Performing system checks...

System check identified no issues (0 silenced).
November 30, 2026 - 14:32:10
Django version 5.2, using settings 'config.settings'
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

**The server is now running.** Leave this terminal open — the server stays alive as long as the terminal does.

---

## Step 10 — Open the site 🎉

Open a **browser** and visit:

**http://127.0.0.1:8000/**

You should see:
- A dark navbar with **"Ask Yogita Anything"**
- A purple gradient hero with **"Share a public link. Receive anonymous messages."**
- Three numbered cards explaining how it works
- A blue "privacy promise" note at the bottom

---

## 🎯 Try these in the first 2 minutes

### Test 1 — View a public wall (logged out)

Visit **http://127.0.0.1:8000/u/yogita/**

You should see:
- ✅ Avatar with `Y`
- ✅ **"Yogita"**, `@yogita`, bio: *"CS final year · book lover · ask me anything 🌸"*
- ✅ **4 approved messages** in cards
- ✅ The 3 pending + 2 rejected messages are **hidden** (that's correct — only approved shows publicly)

### Test 2 — Log in as Yogita (the owner)

1. Click **Log in** in the navbar (or visit `/accounts/login/`)
2. Username: `yogita` | Password: `DemoPass123!`
3. You're in! The navbar now shows:
   - **Hi, yogita** on the right
   - **Inbox** with a **red badge `3`** (the pending messages)
   - **My wall**
   - **Logout**

### Test 3 — Approve a message

1. Click **Inbox** in the navbar
2. You see three tabs: **Pending (3)**, Approved (4), Rejected (2)
3. Click **✅ Approve** on *"What's your favourite book? 📚"*
4. Toast appears: *"Message approved — it's now on your wall."*
5. Click **My wall** → the message is now visible on the public wall 🎉

### Test 4 — Log in as Rahul and send a message

1. Logout from the top-right
2. Log in as `rahul` / `DemoPass123!`
3. Visit **http://127.0.0.1:8000/u/yogita/**
4. Button says **"Already sent today"** — because Rahul already sent one today (from the seed data) ✅
5. Visit **http://127.0.0.1:8000/accounts/signup/** → create a fresh user → try sending → form appears

That's the full loop working.

---

## 🛠️ Common errors and how to fix them

### Error: `'python' is not recognized`

Python isn't in your PATH.

**Fix:**
1. Reinstall Python from python.org
2. **During install**, check **"Add Python to PATH"** ✅
3. Restart your terminal (close and reopen Command Prompt)
4. Verify: `python --version`

---

### Error: `mysql: command not found`

MySQL's `bin` folder isn't in your PATH.

**Fix (permanent):**
1. Find your MySQL install folder. Usually: `C:\Program Files\MySQL\MySQL Server 8.0\bin`
2. **Windows key** → type **"environment variables"** → click **"Edit the system environment variables"**
3. Click **"Environment Variables..."**
4. Under "User variables", select **`Path`** → **Edit** → **New** → paste `C:\Program Files\MySQL\MySQL Server 8.0\bin`
5. Click OK on all three windows
6. **Close and reopen your terminal** (critical — existing terminals won't see the change)
7. Verify: `mysql --version`

**Fix (temporary — one-off):**
```cmd
"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p
```

---

### Error: `pip.exe was blocked by your organization's Device Guard policy`

Your machine has a security policy blocking `pip.exe`.

**Fix:** Use `python -m pip` instead of `pip` — **every time**.

```cmd
python -m pip install -r requirements.txt
```

This uses `python.exe` directly, bypassing the blocked file.

---

### Error: `Unknown command: 'seed'`

The seed command file is missing or in the wrong place.

**Fix — verify the folder structure:**

```cmd
dir board\management
```

Should show `__init__.py` and `commands`.
Then:

```cmd
dir board\management\commands
```

Should show `__init__.py` and `seed.py`.

If `__init__.py` files are missing, create them:

```cmd
type nul > board\management\__init__.py
type nul > board\management\commands\__init__.py
```

---

### Error: `TemplateDoesNotExist: board/profile.html`

The template file is in the wrong location.

**Fix:** Templates belong in the **project root's** `templates/` folder, not inside the `board/` app folder.

```cmd
dir templates\board
```

Should show: `profile.html`, `ask.html`, `inbox.html`.

If you see them at `board/templates/board/` instead — that's the wrong place. Move them:

```cmd
move board\templates\board\profile.html templates\board\profile.html
move board\templates\board\ask.html templates\board\ask.html
move board\templates\board\inbox.html templates\board\inbox.html
```

---

### Error: `django.db.utils.OperationalError: (1045, "Access denied for user 'root'@'localhost'")`

Your `.env` has the wrong MySQL password.

**Fix:** Edit `.env` and set `DB_PASSWORD=` to your actual MySQL root password. No quotes around it.

```cmd
notepad .env
```

---

### Error: `django.db.utils.OperationalError: (1049, "Unknown database 'ask_yogita_anything'")`

The database hasn't been created yet.

**Fix:** Run Step 6 again. Verify it exists:

```cmd
mysql -u root -p -e "SHOW DATABASES;"
```

---

### Error: Emoji show as `????` in messages

The database wasn't created with `utf8mb4`. This usually means Step 6 was run without the `CHARACTER SET utf8mb4` clause.

**Fix:**

```cmd
mysql -u root -p
```

```sql
ALTER DATABASE ask_yogita_anything CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
exit;
```

Then re-seed:

```cmd
python manage.py seed --fresh
```

---

### Error: `dubious ownership in repository`

Git doesn't trust the folder owner. Common after renaming or moving a cloned folder.

**Fix:** Copy the exact command Git prints in the error. It looks like:

```cmd
git config --global --add safe.directory E:/workspace/ask-yogita-anything
```

Run that once. Fixed.

---

### Port 8000 is already in use

Something else is running on port 8000 (often a leftover `runserver`).

**Fix:** Kill the existing server, **or** run on a different port:

```cmd
python manage.py runserver 8001
```

Then visit **http://127.0.0.1:8001/**.

---

## 🧪 How to test that everything works

Run the test suite:

```cmd
python manage.py test
```

**Expected (last lines):**

```
Found 34 test(s).
...
Ran 34 tests in ~Xs

OK
Destroying test database for alias 'default'...
```

If you see `Ran 34 tests` + `OK` — **the entire app works correctly**. All 34 tests pass.

---

## 🔧 Getting admin access (optional)

To explore `/admin/` and edit data directly:

```cmd
python manage.py createsuperuser
```

Fill in:
- **Username:** `admin` (or anything)
- **Email:** your email (can be blank)
- **Password:** something strong

Then visit **http://127.0.0.1:8000/admin/** and log in. You'll see the Django admin panel where you can browse users, profiles, messages, etc.

> 💡 **This is useful for viva demos** — you can show your teacher how the messages look in the raw database, and prove that `Message` has **no sender field**.

---

## 🛑 How to stop the server

In the terminal running `python manage.py runserver`, press:

**`Ctrl + C`**

The server stops. Your data persists in MySQL. Next time, just run `python manage.py runserver` again (and `venv\Scripts\activate` first if the terminal is new).

---

## 📚 Next: what to read

Once the site is running, read these in order:

1. **`README.md`** — the 30-second overview
2. **`PROJECT_GUIDE.md` §9** — the anonymity guarantee (the star feature)
3. **`PROJECT_GUIDE.md` §6** — the guided study path (2.5 hours)
4. **`board/tests.py`** — see how the tests verify the design

The project will make much more sense once you understand **why** it's designed this way.

---

## 🆘 Still stuck?

If none of the fixes above helped:

1. **Copy the full error text** (not a screenshot — the actual text from the terminal)
2. **Note which step you're on** (e.g., "failed at Step 7 — migrate")
3. **Paste the output of:**
   ```cmd
   python --version
   mysql --version
   python -m django --version
   dir
   ```
4. Ask your instructor, or open an issue on the GitHub repo

The error messages in Django are usually very helpful — the last line is often the actual cause.

---

Happy building! 🚀