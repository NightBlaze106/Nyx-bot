import os
import re
import logging
import sqlite3
import httpx
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, MessageHandler, filters, ContextTypes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
ODESLI_API = "https://api.song.link/v1-alpha.1/links"

# --- DB setup ---
def init_db():
    conn = sqlite3.connect("mappings.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS mappings (
            yt_id TEXT PRIMARY KEY,
            spotify_url TEXT,
            title TEXT,
            artist TEXT,
            thumbnail TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def get_cached(yt_id):
    conn = sqlite3.connect("mappings.db")
    row = conn.execute(
        "SELECT spotify_url, title, artist, thumbnail FROM mappings WHERE yt_id = ?",
        (yt_id,)
    ).fetchone()
    conn.close()
    return row

def save_mapping(yt_id, spotify_url, title, artist, thumbnail):
    conn = sqlite3.connect("mappings.db")
    conn.execute(
        "INSERT OR REPLACE INTO mappings VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)",
        (yt_id, spotify_url, title, artist, thumbnail)
    )
    conn.commit()
    conn.close()

# --- Odesli lookup ---
async def odesli_lookup(url: str):
    """
    Calls Odesli (song.link) API and returns (spotify_url, title, artist, thumbnail).
    Returns None if not found or Spotify link unavailable.
    """
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(ODESLI_API, params={"url": url, "userCountry": "IN"})
        resp.raise_for_status()
        data = resp.json()

    # Spotify link
    platforms = data.get("linksByPlatform", {})
    spotify_entry = platforms.get("spotify")
    if not spotify_entry:
        return None

    spotify_url = spotify_entry.get("url")

    # Song metadata from entityUniqueId
    entity_id = data.get("entityUniqueId", "")
    entities = data.get("entitiesByUniqueId", {})
    entity = entities.get(entity_id, {})

    title = entity.get("title", "Unknown Title")
    artist = entity.get("artistName", "Unknown Artist")
    thumbnail = entity.get("thumbnailUrl", "")

    return spotify_url, title, artist, thumbnail

# --- URL detection ---
YT_PATTERN = re.compile(
    r"https?://music\.youtube\.com/watch\?[^\s]*|"
    r"https?://(?:www\.)?youtube\.com/watch\?[^\s]*|"
    r"https?://youtu\.be/[^\s]+"
)

def extract_yt_url(text: str):
    match = YT_PATTERN.search(text)
    return match.group(0) if match else None

def extract_yt_id(url: str):
    m = re.search(r"[?&]v=([a-zA-Z0-9_-]+)", url)
    if m:
        return m.group(1)
    m = re.search(r"youtu\.be/([a-zA-Z0-9_-]+)", url)
    if m:
        return m.group(1)
    return None

# --- Main handler ---
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.text:
        return

    url = extract_yt_url(msg.text)
    if not url:
        return

    yt_id = extract_yt_id(url)

    # Cache hit
    if yt_id:
        cached = get_cached(yt_id)
        if cached:
            spotify_url, title, artist, thumbnail = cached
            await send_reply(msg, title, artist, spotify_url, thumbnail, from_cache=True)
            return

    processing_msg = await msg.reply_text("🎵 Finding on Spotify…")

    try:
        result = await odesli_lookup(url)
    except httpx.HTTPStatusError as e:
        logger.error(f"Odesli HTTP error: {e}")
        await processing_msg.edit_text("❌ Odesli API error. Try again later.")
        return
    except Exception as e:
        logger.error(f"Odesli lookup failed: {e}")
        await processing_msg.edit_text("❌ Something went wrong. Try again.")
        return

    if not result:
        await processing_msg.edit_text("❌ Couldn't find this track on Spotify.")
        return

    spotify_url, title, artist, thumbnail = result

    if yt_id:
        save_mapping(yt_id, spotify_url, title, artist, thumbnail)

    await processing_msg.delete()
    await send_reply(msg, title, artist, spotify_url, thumbnail)

async def send_reply(msg, title, artist, spotify_url, thumbnail, from_cache=False):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("▶ Open in Spotify", url=spotify_url)]
    ])
    cache_note = " · _cached_" if from_cache else ""
    text = f"🎧 *{title}*\n_{artist}_\n\n[Open in Spotify]({spotify_url}){cache_note}"
    await msg.reply_text(text, parse_mode="Markdown", reply_markup=keyboard)

# --- Entry point ---
def main():
    init_db()
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    logger.info("Bot is running...")
    app.run_polling(drop_pending_updates=True)
    # PythonAnywhere: This long-polling approach keeps the process alive continuously.
    # No additional keepalive script needed.

if __name__ == "__main__":
    main()
