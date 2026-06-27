# PythonAnywhere Deployment

This is the easiest deployment path for this Telegram bot.

Use an **Always-on task** to run the bot with Telegram polling. You do not need Docker, PostgreSQL, Redis, or a web app for the first version.

## Important

PythonAnywhere free accounts may restrict outbound internet access. If Telegram or OpenRouter requests fail, upgrade to a paid account or ask PythonAnywhere support whether your target API domains are allowed.

## 1. Upload The Project

On your computer, zip the `architectural-concept-process` folder.

Upload it to PythonAnywhere:

1. Open PythonAnywhere.
2. Go to **Files**.
3. Upload the zip into `/home/YOUR_USERNAME/`.
4. Open a Bash console.
5. Run:

```bash
cd ~
unzip architectural-concept-process.zip
```

The final folder should be:

```text
/home/YOUR_USERNAME/architectural-concept-process
```

## 2. Create Python Virtual Environment

In the PythonAnywhere Bash console:

```bash
mkvirtualenv --python=/usr/bin/python3.12 archbot
cd ~/architectural-concept-process
pip install -r requirements.txt
```

If Python 3.12 is not available in your PythonAnywhere account, use the newest Python version shown in your Bash console.

## 3. Create `.env`

```bash
cd ~/architectural-concept-process
cp .env.pythonanywhere.example .env
nano .env
```

Fill these:

```env
BOT_TOKEN=your_telegram_bot_token
OPENROUTER_API_KEY=your_openrouter_key
```

Keep these for easy setup:

```env
DATABASE_URL=sqlite+aiosqlite:///./architectural_studio.db
REDIS_URL=
AUTO_CLAIM_FIRST_OWNER=true
ENABLED_PROVIDERS=openrouter,mock
```

Save in nano:

```text
CTRL+O
ENTER
CTRL+X
```

## 4. Initialize The Database

```bash
cd ~/architectural-concept-process
alembic upgrade head
```

## 5. Test The Bot Manually

```bash
cd ~/architectural-concept-process
python -m app.main bot
```

Open your bot in Telegram and send:

```text
/start
```

The first person who sends `/start` becomes the owner/admin automatically.

Stop the manual test with:

```text
CTRL+C
```

## 6. Keep It Running Online

PythonAnywhere:

1. Go to **Tasks**.
2. Find **Always-on tasks**.
3. Add this command:

```bash
/home/YOUR_USERNAME/architectural-concept-process/scripts/pythonanywhere_run_bot.sh
```

Replace `YOUR_USERNAME` with your PythonAnywhere username.

Start the task.

## 7. Check Logs

If the bot does not answer:

1. Open PythonAnywhere.
2. Go to **Tasks**.
3. Open the Always-on task log.
4. Look for errors about token, database, package install, Telegram network, or OpenRouter network.

## 8. First Owner Setup

After the task is running, open Telegram and send:

```text
/start
```

You should see:

```text
Owner setup complete.
```

After that, when new users join, the bot sends you a notification.

