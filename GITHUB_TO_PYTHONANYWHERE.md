# GitHub To PythonAnywhere

This is the recommended path:

`Your computer -> GitHub -> PythonAnywhere`

The important rule: **do not upload `.env` to GitHub**. It contains your bot token and API keys. The `.gitignore` file already blocks it.

## Part 1: Create GitHub Repo

1. Go to GitHub.
2. Click **New repository**.
3. Name it:

```text
architectural-concept-process
```

4. Choose **Private**.
5. Do not add README, `.gitignore`, or license on GitHub because the project already has files.
6. Click **Create repository**.

## Part 2: Upload From Your Computer

Open PowerShell on your computer:

```powershell
cd C:\Users\msi\Documents\Codex\2026-06-27\hi-2\outputs\architectural-concept-process
git init
git add .
git commit -m "Initial architectural Telegram bot"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/architectural-concept-process.git
git push -u origin main
```

Replace:

```text
YOUR_GITHUB_USERNAME
```

with your GitHub username.

If PowerShell says `git` is not found, install Git for Windows:

```text
https://git-scm.com/download/win
```

Then close and reopen PowerShell.

## Part 3: Clone On PythonAnywhere

Open PythonAnywhere Bash console:

```bash
cd ~
git clone https://github.com/YOUR_GITHUB_USERNAME/architectural-concept-process.git
cd architectural-concept-process
```

If the repo is private, GitHub may ask for username and password. Use your GitHub username and a GitHub Personal Access Token instead of your password.

## Part 4: Create Virtual Environment

```bash
mkvirtualenv --python=python3.12 archbot
cd ~/architectural-concept-process
pip install -r requirements.txt
```

If `python3.12` is not available, use the newest Python version available in your PythonAnywhere account.

## Part 5: Create `.env` On PythonAnywhere

Never get `.env` from GitHub. Create it directly on PythonAnywhere:

```bash
cd ~/architectural-concept-process
cp .env.pythonanywhere.example .env
nano .env
```

Fill:

```env
BOT_TOKEN=your_telegram_bot_token
OPENROUTER_API_KEY=your_openrouter_key
```

Keep:

```env
DATABASE_URL=sqlite+aiosqlite:///./architectural_studio.db
REDIS_URL=
AUTO_CLAIM_FIRST_OWNER=true
ENABLED_PROVIDERS=openrouter,mock
```

Save:

```text
CTRL+O
ENTER
CTRL+X
```

## Part 6: Initialize Database

```bash
cd ~/architectural-concept-process
alembic upgrade head
```

## Part 7: Test Bot

```bash
python -m app.main bot
```

Open your bot in Telegram and send:

```text
/start
```

If it responds, stop the manual test:

```text
CTRL+C
```

## Part 8: Keep Bot Online

On PythonAnywhere:

1. Go to **Tasks**.
2. Go to **Always-on tasks**.
3. Add this command:

```bash
/home/YOUR_PYTHONANYWHERE_USERNAME/architectural-concept-process/scripts/pythonanywhere_run_bot.sh
```

Replace:

```text
YOUR_PYTHONANYWHERE_USERNAME
```

with your PythonAnywhere username.

Start the task.

## Updating Later

When I change the code later, push to GitHub again from your computer:

```powershell
git add .
git commit -m "Update bot"
git push
```

Then on PythonAnywhere:

```bash
cd ~/architectural-concept-process
git pull
pip install -r requirements.txt
alembic upgrade head
```

Restart the Always-on task.

