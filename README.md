# YT Music → Spotify Telegram Bot

Posts a Spotify button whenever anyone shares a YouTube or YT Music link in your group. No Spotify account needed — uses Odesli (song.link) for instant, accurate matching.

---

## Setup (~10 mins)

### 1. Get your Telegram bot token

1. Open Telegram → search `@BotFather`
2. Send `/newbot` → give it a name and a username (username must end in `bot`, e.g. `mymusic_bot`)
3. Copy the token it gives you — looks like `123456789:ABCdef...`

### 2. Add bot to your group + make it work

1. Open your group → tap the group name at top → **Add Members** → search your bot's username → add it
2. Tap the group name again → **Edit** → **Administrators** → **Add Admin** → select your bot
3. Give it at minimum: **Read Messages** — no other permissions needed
4. **Important:** Go to `@BotFather` → `/setprivacy` → select your bot → choose **Disable**
   - This lets the bot read all group messages, not just commands

### 3. Get your Group Chat ID (needed for Railway logs/debugging)

1. Add `@userinfobot` to your group temporarily → it'll reply with the group's chat ID
2. Note it down (starts with `-100...`), then remove the bot

---

## Deploy to Railway (free)

1. Push this folder to a GitHub repo
2. Go to [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub**
3. Select your repo
4. Go to **Variables** tab → add:

```
TELEGRAM_TOKEN=your_token_here
```

5. Go to **Settings** → set **Start Command** to:
```
   python bot.py
```
6. Railway auto-deploys. Check the **Logs** tab — you should see `Bot is running...`

---

## How it works

- Anyone posts a YouTube / YT Music link in the group
- Bot calls [Odesli (song.link)](https://odesli.co) — a free cross-platform link resolver — no API key needed
- Replies with track name, artist, and an **Open in Spotify** button
- Results are cached in SQLite so the same link never hits the API twice

---

## Troubleshooting

**Bot not responding?**
- Check that privacy mode is **disabled** via `@BotFather` → `/setprivacy`
- Make sure the bot is an admin in the group
- Check Railway logs for errors

**Bot says "Couldn't find this track on Spotify"?**
- The track may not be on Spotify, or Odesli hasn't indexed it yet
- More common with regional releases, remixes, or very new uploads

**Odesli API error?**
- Odesli is free and has no auth, but can occasionally be slow — the bot will say to try again
- Free tier has a soft rate limit (~10 req/s), which is fine for group use