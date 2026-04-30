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

### 3. Get your Group Chat ID (optional, for debugging)

1. Add `@userinfobot` to your group temporarily → it'll reply with the group's chat ID
2. Note it down (starts with `-100...`), then remove the bot

---

## Deploy to PythonAnywhere (Free & Always Running)

PythonAnywhere is perfect for this bot — it's free, stays alive 24/7, and Telegram is already whitelisted. No need to deploy to GitHub first.

### Step 1: Create PythonAnywhere account

1. Go to [pythonanywhere.com](https://www.pythonanywhere.com) → **Sign up** → choose **Free account**
2. Verify your email

### Step 2: Upload your bot files

1. Log in → go to **Files** tab
2. Create a new folder: `telegram-bot`
3. Click into it → **Upload a new file**
4. Upload these files:
   - `bot.py` (your main bot file)
   - Create a file named `requirements.txt` with this content:
     ```
     python-telegram-bot
     httpx
     ```

### Step 3: Install dependencies

1. Go to **Web** tab → **Add a new web app**
2. Click **Manual configuration** → select **Python 3.10**
3. Go to **Consoles** → **Bash console**
4. Run:
   ```bash
   cd telegram-bot
   pip install --user -r requirements.txt
   ```

### Step 4: Create the worker script

1. Go to **Web** → find your web app → scroll to **Web app** section → **Reload app**
2. Go to **Files** → open `telegram-bot` folder
3. Create a new file `run_bot.py` with this content:
   ```python
   import subprocess
   import sys
   
   # Run the bot in the background
   subprocess.Popen([sys.executable, "bot.py"])
   ```

4. Go to **Consoles** → **Bash console** → run:
   ```bash
   cd telegram-bot
   nohup python run_bot.py > bot.log 2>&1 &
   ```

### Step 5: Set environment variable

1. Go to **Web** tab → **Web app settings** → **Environment variables**
2. Add:
   ```
   TELEGRAM_TOKEN=your_token_here
   ```
   (Replace with your actual token from `@BotFather`)

### Step 6: Check if it's running

1. Go to **Consoles** → **Bash console** → run:
   ```bash
   ps aux | grep bot.py
   ```
   You should see your bot process running.

2. Check logs:
   ```bash
   tail -f telegram-bot/bot.log
   ```
   Should show `Bot is running...`

---

## How it works

- Anyone posts a YouTube / YT Music link in the group
- Bot calls [Odesli (song.link)](https://odesli.co) — a free cross-platform link resolver, no API key needed
- Replies with track name, artist, and an **Open in Spotify** button
- Results are cached in SQLite so the same link never hits the API twice

---

## Troubleshooting

**Bot not responding in the group?**
- ✅ Make sure privacy mode is **disabled**: `@BotFather` → `/setprivacy` → select bot → **Disable**
- ✅ Confirm bot is an admin in the group
- ✅ Check PythonAnywhere logs: **Consoles** → **Bash** → `tail -f telegram-bot/bot.log`

**How do I restart the bot?**
1. Go to **Consoles** → **Bash console**
2. Kill the process: `pkill -f "python.*bot.py"`
3. Restart: `nohup python telegram-bot/run_bot.py > telegram-bot/bot.log 2>&1 &`

**Bot says "Couldn't find this track on Spotify"?**
- The track may not be on Spotify, or Odesli hasn't indexed it yet
- More common with regional releases, remixes, or very new uploads

**Odesli API error?**
- Odesli is free and has no auth, but can occasionally be slow — the bot will say to try again
- Free tier has a soft rate limit (~10 req/s), which is fine for group use

**Bot process isn't running?**
- Check if it crashed: `tail -20 telegram-bot/bot.log`
- Restart it with the steps above

---

## Keep bot alive (PythonAnywhere)

The bot uses long-polling so it stays alive as long as the process runs. However, PythonAnywhere may occasionally pause free accounts if idle for very long periods.

To keep it 100% alive:
1. Visit your PythonAnywhere dashboard once every 24-48 hours (or set a browser bookmark reminder)
2. Alternatively, add this to your group: `@PythonAnywhereKeepaliveBot` (helps prevent idle suspension)

---

## Need to update the bot code?

1. Go to **Files** → `telegram-bot` folder
2. Click on `bot.py` → edit directly in the browser or upload new version
3. Restart the bot (see troubleshooting above)
