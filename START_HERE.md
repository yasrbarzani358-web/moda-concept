# Start Here

I prepared the project so you do not need to know your Telegram ID.

## 1. Regenerate The Bot Token

The token was pasted in chat, so create a fresh one in BotFather:

1. Open Telegram.
2. Open `@BotFather`.
3. Send `/mybots`.
4. Choose your bot.
5. Go to `API Token`.
6. Revoke the old token and copy the new token.

## 2. Put The Token In `.env`

Open `.env` and replace:

```env
BOT_TOKEN=PUT_NEW_BOT_TOKEN_HERE
```

with your new token.

Keep:

```env
AUTO_CLAIM_FIRST_OWNER=true
ENABLED_PROVIDERS=openrouter,mock
```

## 3. Start The Bot

Run:

```bash
docker compose up --build
```

In a second terminal, run once:

```bash
docker compose exec app alembic upgrade head
```

## 4. Become The Owner

Open your bot in Telegram and send:

```text
/start
```

Because `AUTO_CLAIM_FIRST_OWNER=true`, the first person who starts the bot becomes the owner/admin automatically.

After that, you will receive notifications when new users join.

