import io
from os import environ
from telethon import TelegramClient, events, Button
from telethon.tl.types import InputBotInlineResult, InputBotInlineMessageMediaAuto
from functions import *

API_ID = environ.get('@text2v_bot')
API_HASH = environ.get('API_HASH')
BOT_TOKEN = environ.get('7179098968:AAHyb4aobpYX16ewdwpaTTqZ_21hClrS1AQ)

TEXT_BYTE_LIMIT = 300
AUDIO_FORMAT = 'mp3'

client = TelegramClient('tiktok_tts_bot', API_ID, API_HASH).start(bot_token=BOT_TOKEN)

user_text = {}
user_stats = {}  # Track user statistics

@client.on(events.NewMessage(pattern='/start'))
async def start_handler(event):
    welcome_message = """
🎙️ **Welcome to Text-to-Voice Bot!** 🎙️

Transform your text into natural-sounding speech using TikTok's TTS service.

✨ **How to use:**
1️⃣ Send me any text message
2️⃣ Choose from 45+ voice options
3️⃣ Receive your audio file instantly!

🎭 **Voice Categories:**
• English (US, UK, AU)
• Multiple Languages (French, German, Spanish, etc.)
• Character Voices (Star Wars, Scream, etc.)
• Singing Voices

📝 **Commands:**
/help - Detailed instructions
/voices - Browse all voices
/examples - Sample texts to try
/stats - Your usage statistics
/about - About this bot

🚀 **Let's get started!** Just send me some text.
"""
    buttons = [
        [Button.inline("🎤 Browse Voices", b"browse_voices"), Button.inline("❓ Help", b"help")],
        [Button.url("⭐ Source Code", url="https://github.com/Harshit-shrivastav/TikTok-TTS-Bot")]
    ]
    await event.reply(welcome_message, buttons=buttons)

@client.on(events.NewMessage(func=lambda e: e.is_private and not e.text.startswith('/'), pattern=r'(?!^/).*'))
async def text_input_handler(event):
    user_id = event.sender_id
    text = event.text
    user_text[user_id] = text

    # Character count
    char_count = len(text)
    byte_count = len(text.encode('utf-8'))

    # Create a preview of the text (truncate if too long)
    preview = text if len(text) <= 100 else text[:97] + "..."

    message = f"""
📝 **Text Received!**

💬 **Your message:**
_{preview}_

📊 **Statistics:**
• Characters: {char_count}
• Bytes: {byte_count}/{TEXT_BYTE_LIMIT}

🎙️ **Now, choose a voice category:**
"""

    # Create category buttons
    category_buttons = [
        [Button.inline("🇺🇸 English US", b"cat_en_us"), Button.inline("🌍 UK/AU English", b"cat_en_other")],
        [Button.inline("🗣️ European", b"cat_european"), Button.inline("🌎 Spanish/Port", b"cat_hispanic")],
        [Button.inline("🌏 Asian", b"cat_asian"), Button.inline("🎭 Characters", b"cat_characters")],
        [Button.inline("🎤 Singing", b"cat_singing"), Button.inline("📋 View All", b"cat_all")]
    ]

    if byte_count > TEXT_BYTE_LIMIT:
        await event.reply(f"❌ **Text too long!**\n\nYour text is {byte_count} bytes, but the limit is {TEXT_BYTE_LIMIT} bytes.\n\n✂️ Please shorten your message and try again.")
        return

    await event.reply(message, buttons=category_buttons)

@client.on(events.NewMessage(pattern='/help'))
async def help_handler(event):
    help_message = """
❓ **Help & Instructions**

🎯 **How to use this bot:**

1️⃣ **Send Text**
   Just type or paste any text message to the bot

2️⃣ **Choose Category**
   Select a voice category from the menu

3️⃣ **Pick a Voice**
   Browse voices and select your favorite

4️⃣ **Get Audio**
   Receive your audio file instantly!

📏 **Limitations:**
• Maximum text length: {limit} bytes
• Supported format: MP3

🎤 **Available Categories:**
• 🇺🇸 English US (5 voices)
• 🌍 English UK/AU (4 voices)
• 🗣️ European Languages (5 voices)
• 🌎 Spanish & Portuguese (9 voices)
• 🌏 Asian Languages (8 voices)
• 🎭 Character Voices (6 voices)
• 🎤 Singing Voices (8 voices)

💡 **Tips:**
• Keep text concise for better quality
• Try different voices for different moods
• Use punctuation for natural pauses
• Character voices work best with short phrases

📝 **Commands:**
/start - Start the bot and see welcome message
/help - Show this detailed help message
/voices - Browse all available voices
/examples - See example texts to try
/stats - View your usage statistics
/about - Learn more about this bot

🐛 **Having issues?**
Contact support or check the source code!
""".format(limit=TEXT_BYTE_LIMIT)
    await event.reply(help_message, buttons=[[Button.inline("🏠 Back to Start", b"start")]])

@client.on(events.NewMessage(pattern='/examples'))
async def examples_handler(event):
    examples_message = """
💡 **Example Texts to Try**

📚 **Stories:**
"Once upon a time, in a land far away, there lived a brave knight who sought adventure."

🎬 **Movie Quotes:**
"May the force be with you, always."
"I am your father!" (Try with character voices!)

🎵 **Song Lyrics:**
"Imagine all the people, living life in peace."

🤖 **Tech:**
"The future of artificial intelligence is here, transforming our world every day."

😄 **Fun:**
"Why did the scarecrow win an award? Because he was outstanding in his field!"

🌍 **Languages:**
"Bonjour! Comment allez-vous aujourd'hui?" (French)
"Hola, ¿cómo estás?" (Spanish)
"こんにちは！お元気ですか？" (Japanese)

🎭 **Character Voices:**
Try short, dramatic phrases like:
"What's your favorite scary movie?"
"That's no moon, it's a space station!"

✨ **Click below to start creating!**
"""
    buttons = [
        [Button.inline("🎤 Try a Voice", b"browse_voices")],
        [Button.inline("🏠 Back to Start", b"start")]
    ]
    await event.reply(examples_message, buttons=buttons)

@client.on(events.NewMessage(pattern='/voices'))
async def voices_command_handler(event):
    await show_voice_categories(event, is_callback=False)

@client.on(events.NewMessage(pattern='/stats'))
async def stats_handler(event):
    user_id = event.sender_id
    stats = user_stats.get(user_id, {"total": 0, "favorite_voice": "None"})

    stats_message = f"""
📊 **Your Statistics**

🎙️ **Total audio generated:** {stats['total']}
⭐ **Most used voice:** {stats.get('favorite_voice', 'None')}

🏆 **Keep creating amazing audio!**

💡 **Tip:** Try exploring different voice categories to find your perfect match!
"""
    buttons = [
        [Button.inline("🎤 Create Audio", b"browse_voices")],
        [Button.inline("🏠 Back to Start", b"start")]
    ]
    await event.reply(stats_message, buttons=buttons)

@client.on(events.NewMessage(pattern='/about'))
async def about_handler(event):
    about_message = """
ℹ️ **About Text-to-Voice Bot**

🎙️ This bot converts your text into natural-sounding speech using TikTok's advanced Text-to-Speech (TTS) technology.

✨ **Features:**
• 45+ unique voices
• Multiple languages support
• Character & singing voices
• Instant MP3 generation
• No registration required
• Completely free!

🔧 **Technology:**
• Powered by TikTok TTS API
• Built with Telethon
• Deployed on cloud infrastructure

👨‍💻 **Developer:** Harshit Shrivastav

🌟 **Version:** 2.0 (Enhanced UI)

📄 **License:** Open Source

🐛 **Found a bug or have suggestions?**
Check out our GitHub repository!
"""
    await event.reply(about_message, buttons=[[Button.url("⭐ GitHub Repo", url="https://github.com/Harshit-shrivastav/TikTok-TTS-Bot")]])

async def show_voice_categories(event, is_callback=True):
    message = """
🎤 **Voice Categories**

Choose a category to see available voices:
"""
    category_buttons = [
        [Button.inline("🇺🇸 English US (5)", b"cat_en_us"), Button.inline("🌍 UK/AU (4)", b"cat_en_other")],
        [Button.inline("🗣️ European (5)", b"cat_european"), Button.inline("🌎 Spanish/Port (9)", b"cat_hispanic")],
        [Button.inline("🌏 Asian (8)", b"cat_asian"), Button.inline("🎭 Characters (6)", b"cat_characters")],
        [Button.inline("🎤 Singing (8)", b"cat_singing"), Button.inline("📋 View All (45)", b"cat_all")]
    ]

    if is_callback:
        await event.edit(message, buttons=category_buttons)
    else:
        await event.reply(message, buttons=category_buttons)

@client.on(events.CallbackQuery())
async def callback_handler(event):
    user_id = event.sender_id
    data = event.data.decode() if isinstance(event.data, bytes) else event.data

    # Handle navigation callbacks
    if data == "help":
        help_message = """
❓ **Quick Help**

1️⃣ Send any text message
2️⃣ Choose a voice category
3️⃣ Select a voice
4️⃣ Get your audio!

Max length: {limit} bytes
Format: MP3

Use /help for detailed instructions
""".format(limit=TEXT_BYTE_LIMIT)
        await event.edit(help_message, buttons=[[Button.inline("🏠 Back", b"start")]])
        return

    if data == "start":
        welcome_message = """
🎙️ **Welcome to Text-to-Voice Bot!** 🎙️

Transform your text into natural-sounding speech using TikTok's TTS service.

✨ **How to use:**
1️⃣ Send me any text message
2️⃣ Choose from 45+ voice options
3️⃣ Receive your audio file instantly!

🎭 **Voice Categories:**
• English (US, UK, AU)
• Multiple Languages (French, German, Spanish, etc.)
• Character Voices (Star Wars, Scream, etc.)
• Singing Voices

📝 **Commands:**
/help - Detailed instructions
/voices - Browse all voices
/examples - Sample texts to try
/stats - Your usage statistics
/about - About this bot

🚀 **Let's get started!** Just send me some text.
"""
        buttons = [
            [Button.inline("🎤 Browse Voices", b"browse_voices"), Button.inline("❓ Help", b"help")],
            [Button.url("⭐ Source Code", url="https://github.com/Harshit-shrivastav/TikTok-TTS-Bot")]
        ]
        await event.edit(welcome_message, buttons=buttons)
        return

    if data == "browse_voices":
        await show_voice_categories(event)
        return

    if data == "stats":
        stats = user_stats.get(user_id, {"total": 0, "favorite_voice": "None"})
        stats_message = f"""
📊 **Your Statistics**

🎙️ **Total audio generated:** {stats['total']}
⭐ **Most used voice:** {stats.get('favorite_voice', 'None')}

🏆 **Keep creating amazing audio!**

💡 **Tip:** Try exploring different voice categories to find your perfect match!
"""
        buttons = [
            [Button.inline("🎤 Create Audio", b"browse_voices")],
            [Button.inline("🏠 Back to Start", b"start")]
        ]
        await event.edit(stats_message, buttons=buttons)
        return

    # Handle category selection
    if data.startswith("cat_"):
        await show_category_voices(event, data)
        return

    # Handle voice selection (actual TTS generation)
    selected_voice = data
    await event.answer(f"🎙️ Generating audio...")

    if user_id in user_text:
        text = user_text[user_id]
        if len(text.encode('utf-8')) > TEXT_BYTE_LIMIT:
            await event.reply(f"❌ **Error:** Text must not be over {TEXT_BYTE_LIMIT} UTF-8 bytes.")
            return

        # Show loading message
        loading_msg = await event.respond("⏳ **Generating your audio...**\n\n🎙️ Please wait a moment...")

        audio_data = generate_audio(text, selected_voice)

        if audio_data:
            audio_file = io.BytesIO(audio_data)
            audio_file.name = f"audio.{AUDIO_FORMAT}"

            # Update statistics
            if user_id not in user_stats:
                user_stats[user_id] = {"total": 0, "voices": {}}
            user_stats[user_id]["total"] += 1
            user_stats[user_id]["voices"][selected_voice] = user_stats[user_id]["voices"].get(selected_voice, 0) + 1
            user_stats[user_id]["favorite_voice"] = max(user_stats[user_id]["voices"], key=user_stats[user_id]["voices"].get)

            success_message = f"""
✅ **Audio Generated Successfully!**

🎙️ Voice: {selected_voice}
📝 Text length: {len(text)} characters
🎵 Format: {AUDIO_FORMAT.upper()}

💡 **Tip:** Try different voices for different effects!

📊 Total audio created: {user_stats[user_id]["total"]}
"""
            buttons = [
                [Button.inline("🔄 Generate Again", b"browse_voices"), Button.inline("📊 My Stats", b"stats")],
                [Button.inline("🏠 Back to Start", b"start")]
            ]
            await client.send_file(event.chat_id, audio_file, caption=success_message, buttons=buttons)
            await loading_msg.delete()
        else:
            error_buttons = [
                [Button.inline("🔄 Try Again", b"browse_voices")],
                [Button.inline("❓ Get Help", b"help"), Button.inline("🏠 Start", b"start")]
            ]
            await loading_msg.edit("❌ **Failed to generate audio.**\n\n😔 Please try again or contact support if the issue persists.", buttons=error_buttons)
    else:
        await event.reply("⚠️ **No text found.**\n\nPlease send a text message first, then select a voice.")

async def show_category_voices(event, category):
    from functions import voices_list, voices_map, voice_categories

    category_map = {
        "cat_en_us": ("🇺🇸 English US Voices", list(range(0, 5))),
        "cat_en_other": ("🌍 English (UK/AU) Voices", list(range(5, 9))),
        "cat_european": ("🗣️ European Language Voices", list(range(9, 14))),
        "cat_hispanic": ("🌎 Spanish & Portuguese Voices", list(range(14, 23))),
        "cat_asian": ("🌏 Asian Language Voices", list(range(23, 31))),
        "cat_characters": ("🎭 Character Voices", list(range(31, 37))),
        "cat_singing": ("🎤 Singing Voices", list(range(37, 45))),
        "cat_all": ("📋 All Voices", list(range(0, 45)))
    }

    if category not in category_map:
        return

    title, indices = category_map[category]

    # Create voice buttons (max 2 per row for better readability)
    voice_buttons = []
    for idx in indices:
        voice_label = voices_list[idx]
        voice_id = voices_map[str(idx + 1)]
        voice_buttons.append([Button.inline(voice_label, data=voice_id.encode())])

    # Add navigation buttons
    voice_buttons.append([Button.inline("⬅️ Back to Categories", b"browse_voices")])

    message = f"""
{title}

🎙️ **Select a voice below:**
(Tap to generate audio with your text)
"""

    await event.edit(message, buttons=voice_buttons)

def main():
    if not check_service_availability():
        return

    print("Bot is running...\nHit ⭐ to github repo, if you liked my work.\nWritten by Harshit-shrivastav.")
    try:
        client.run_until_disconnected()
    except Exception as e:
        print(f"Error running Telegram bot: {e}")

if __name__ == "__main__":
    main()
