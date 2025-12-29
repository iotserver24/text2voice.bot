import io
from os import environ
from telethon import TelegramClient, events, Button
from functions import *

API_ID = environ.get('@text2v_bot')
API_HASH = environ.get('API_HASH')
BOT_TOKEN = environ.get('7179098968:AAHyb4aobpYX16ewdwpaTTqZ_21hClrS1AQ)

TEXT_BYTE_LIMIT = 300
AUDIO_FORMAT = 'mp3'

client = TelegramClient('tiktok_tts_bot', API_ID, API_HASH).start(bot_token=BOT_TOKEN)

user_text = {}

@client.on(events.NewMessage(pattern='/start'))
async def start_handler(event):
    welcome_message = (
        "🎙️ **Welcome to TikTok TTS Bot!** 🤖\n\n"
        "I can convert your text into speech using TikTok's amazing voice collection!\n\n"
        "**📝 How to use:**\n"
        "1️⃣ Send me any text message\n"
        "2️⃣ Choose from 45+ unique voices\n"
        "3️⃣ Receive your audio file instantly\n\n"
        "**⚡ Quick Commands:**\n"
        "• /help - Detailed usage guide\n"
        "• /voices - Browse all available voices\n\n"
        f"**📏 Character limit:** {TEXT_BYTE_LIMIT} UTF-8 characters\n\n"
        "💡 **Tip:** Try character voices or singing modes for fun!"
    )
    buttons = [
        [Button.inline("🎤 Browse Voices", b"browse_voices"), Button.inline("❓ Help", b"help")],
        [Button.url("⭐ Source Code", url="https://github.com/Harshit-shrivastav/TikTok-TTS-Bot")]
    ]
    await event.reply(welcome_message, buttons=buttons)

@client.on(events.NewMessage(pattern='/help'))
async def help_command_handler(event):
    help_message = (
        "📚 **TikTok TTS Bot - User Guide**\n\n"
        "**🚀 Getting Started:**\n"
        "1. Send any text message to the bot\n"
        "2. Choose a voice category\n"
        "3. Select your preferred voice\n"
        "4. Receive your audio file!\n\n"
        "**📋 Available Commands:**\n"
        "• /start - Show welcome message\n"
        "• /help - Display this guide\n"
        "• /voices - Browse all voices\n\n"
        "**⚡ Features:**\n"
        f"• 45+ unique voices across multiple languages\n"
        f"• Character voices (Ghostface, Stitch, C3PO, etc.)\n"
        f"• Singing modes for creative content\n"
        f"• Maximum {TEXT_BYTE_LIMIT} UTF-8 characters per request\n\n"
        "**💡 Tips:**\n"
        "• Use punctuation for natural pauses\n"
        "• Try different voices for different moods\n"
        "• Character voices work great for memes!\n"
        "• Singing voices can make your text melodic\n\n"
        "**🎭 Voice Categories:**\n"
        "🇺🇸 English (US) - 5 voices\n"
        "🇬🇧 English (UK/AU) - 4 voices\n"
        "🌍 International - 23 voices (FR, DE, ES, PT, ID, JP, KR)\n"
        "🎬 Characters - 6 voices (Star Wars, Scream, Disney)\n"
        "🎵 Singing - 8 melodic voices\n\n"
        "Need more help? Contact the developer!"
    )
    await event.reply(help_message)

@client.on(events.NewMessage(pattern='/voices'))
async def voices_command_handler(event):
    category_message = "🎭 **Select a voice category:**\n\n" \
                      "Choose from organized collections of voices"

    voice_category_buttons = [
        [Button.inline("🇺🇸 English (US)", b"cat_en_us"), Button.inline("🇬🇧 English (UK/AU)", b"cat_en_uk")],
        [Button.inline("🌍 International", b"cat_international"), Button.inline("🎬 Characters", b"cat_characters")],
        [Button.inline("🎵 Singing Voices", b"cat_singing"), Button.inline("📋 All Voices", b"cat_all")]
    ]

    await event.reply(category_message, buttons=voice_category_buttons)

@client.on(events.NewMessage(func=lambda e: e.is_private and not e.text.startswith('/'), pattern=r'(?!^/).*'))
async def text_input_handler(event):
    user_id = event.sender_id
    text = event.text

    # Check text length
    char_count = len(text.encode('utf-8'))
    if char_count > TEXT_BYTE_LIMIT:
        await event.reply(
            f"❌ **Text too long!**\n\n"
            f"Your text: **{char_count}** characters\n"
            f"Maximum allowed: **{TEXT_BYTE_LIMIT}** characters\n\n"
            f"Please shorten your text by **{char_count - TEXT_BYTE_LIMIT}** characters and try again."
        )
        return

    user_text[user_id] = text

    # Create organized voice categories
    confirmation_message = (
        f"✅ **Text received!**\n\n"
        f"📝 _\"{text[:100]}{'...' if len(text) > 100 else ''}_\"\n\n"
        f"📊 **Length:** {char_count}/{TEXT_BYTE_LIMIT} characters\n\n"
        f"🎭 **Now select a voice category:**"
    )

    voice_category_buttons = [
        [Button.inline("🇺🇸 English (US)", b"cat_en_us"), Button.inline("🇬🇧 English (UK/AU)", b"cat_en_uk")],
        [Button.inline("🌍 International", b"cat_international"), Button.inline("🎬 Characters", b"cat_characters")],
        [Button.inline("🎵 Singing Voices", b"cat_singing"), Button.inline("📋 All Voices", b"cat_all")]
    ]

    await event.reply(confirmation_message, buttons=voice_category_buttons)

@client.on(events.CallbackQuery())
async def voice_selection_handler(event):
    user_id = event.sender_id
    data = event.data.decode()

    # Handle help button
    if data == "help":
        await show_help(event)
        return

    # Handle browse voices button
    if data == "browse_voices":
        await show_voice_categories(event)
        return

    # Handle voice category selection
    if data.startswith("cat_"):
        await show_category_voices(event, data)
        return

    # Handle voice selection (actual voice ID)
    selected_voice = data

    if user_id not in user_text:
        await event.answer("⚠️ Please send text first!", alert=True)
        return

    text = user_text[user_id]

    # Show loading message
    await event.answer("🎙️ Generating audio...", alert=False)
    loading_msg = await event.respond("⏳ **Processing your request...**\n\n🎤 Converting text to speech with TikTok TTS")

    try:
        audio_data = generate_audio(text, selected_voice)
        if audio_data:
            await loading_msg.edit("✅ **Audio generated successfully!**\n\n📤 Sending your file...")
            audio_file = io.BytesIO(audio_data)
            audio_file.name = f"tts_audio.{AUDIO_FORMAT}"

            # Get voice name from voices_map
            voice_name = next((v for k, v_id in voices_map.items() if v_id == selected_voice and voices_list[int(k)-1]), "Unknown")
            if voice_name != "Unknown":
                voice_name = voices_list[int(next(k for k, v_id in voices_map.items() if v_id == selected_voice))-1]

            caption = f"🎉 **Your audio is ready!**\n\n🎭 Voice: {voice_name}\n📝 Text: \"{text[:50]}{'...' if len(text) > 50 else ''}\""

            await client.send_file(event.chat_id, audio_file, caption=caption)
            await loading_msg.delete()

            # Ask if user wants to generate another
            again_buttons = [[Button.inline("🔄 Generate Another", b"browse_voices"), Button.inline("📖 Help", b"help")]]
            await event.respond("💡 **Want to try another voice?**\n\nJust send me new text or click below:", buttons=again_buttons)
        else:
            await loading_msg.edit(
                "❌ **Failed to generate audio**\n\n"
                "Possible reasons:\n"
                "• TikTok TTS service is temporarily unavailable\n"
                "• Network connection issue\n"
                "• Invalid voice selection\n\n"
                "Please try again in a few moments."
            )
    except Exception as e:
        await loading_msg.edit(f"❌ **An error occurred:**\n\n`{str(e)}`\n\nPlease try again later.")

async def show_help(event):
    help_message = (
        "📚 **TikTok TTS Bot - User Guide**\n\n"
        "**🚀 Getting Started:**\n"
        "1. Send any text message to the bot\n"
        "2. Choose a voice category\n"
        "3. Select your preferred voice\n"
        "4. Receive your audio file!\n\n"
        "**📋 Available Commands:**\n"
        "• /start - Show welcome message\n"
        "• /help - Display this guide\n"
        "• /voices - Browse all voices\n\n"
        "**⚡ Features:**\n"
        f"• 45+ unique voices across multiple languages\n"
        f"• Character voices (Ghostface, Stitch, C3PO, etc.)\n"
        f"• Singing modes for creative content\n"
        f"• Maximum {TEXT_BYTE_LIMIT} UTF-8 characters per request\n\n"
        "**💡 Tips:**\n"
        "• Use punctuation for natural pauses\n"
        "• Try different voices for different moods\n"
        "• Character voices work great for memes!\n"
        "• Singing voices can make your text melodic\n\n"
        "**🎭 Voice Categories:**\n"
        "🇺🇸 English (US) - 5 voices\n"
        "🇬🇧 English (UK/AU) - 4 voices\n"
        "🌍 International - 23 voices (FR, DE, ES, PT, ID, JP, KR)\n"
        "🎬 Characters - 6 voices (Star Wars, Scream, Disney)\n"
        "🎵 Singing - 8 melodic voices\n\n"
        "Need more help? Contact the developer!"
    )
    await event.answer()
    await event.respond(help_message)

async def show_voice_categories(event):
    category_message = "🎭 **Select a voice category:**\n\n" \
                      "Choose from organized collections of voices"

    voice_category_buttons = [
        [Button.inline("🇺🇸 English (US)", b"cat_en_us"), Button.inline("🇬🇧 English (UK/AU)", b"cat_en_uk")],
        [Button.inline("🌍 International", b"cat_international"), Button.inline("🎬 Characters", b"cat_characters")],
        [Button.inline("🎵 Singing Voices", b"cat_singing"), Button.inline("📋 All Voices", b"cat_all")]
    ]

    await event.answer()
    await event.respond(category_message, buttons=voice_category_buttons)

async def show_category_voices(event, category):
    from functions import voices_list, voices_map

    # Define category mappings
    categories = {
        "cat_en_us": (0, 5, "🇺🇸 English (US) Voices"),
        "cat_en_uk": (5, 9, "🇬🇧 English (UK/AU) Voices"),
        "cat_international": (9, 31, "🌍 International Voices"),
        "cat_characters": (31, 37, "🎬 Character Voices"),
        "cat_singing": (37, 45, "🎵 Singing Voices"),
        "cat_all": (0, 45, "📋 All Available Voices")
    }

    if category not in categories:
        await event.answer("Invalid category", alert=True)
        return

    start_idx, end_idx, title = categories[category]

    voice_buttons = []
    for i in range(start_idx, end_idx):
        voice_label = voices_list[i].split(". ", 1)[1] if ". " in voices_list[i] else voices_list[i]
        voice_id = voices_map[str(i + 1)]

        # Add emoji based on voice type
        if i < 5:
            emoji = "👤"
        elif i < 9:
            emoji = "🎙️"
        elif i >= 31 and i < 37:
            emoji = "🎭"
        elif i >= 37:
            emoji = "🎵"
        else:
            emoji = "🌐"

        voice_buttons.append([Button.inline(f"{emoji} {voice_label}", data=voice_id.encode())])

    # Add navigation buttons
    voice_buttons.append([Button.inline("⬅️ Back to Categories", b"browse_voices")])

    await event.answer()
    await event.edit(f"**{title}**\n\nSelect a voice:", buttons=voice_buttons)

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
