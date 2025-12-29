import io
from os import environ
from telethon import TelegramClient, events, Button
from functions import *

API_ID = environ.get('API_ID')
API_HASH = environ.get('API_HASH')
BOT_TOKEN = environ.get('BOT_TOKEN')

TEXT_BYTE_LIMIT = 300
AUDIO_FORMAT = 'mp3'

client = TelegramClient('tiktok_tts_bot', API_ID, API_HASH).start(bot_token=BOT_TOKEN)

user_text = {}

@client.on(events.NewMessage(pattern='/start'))
async def start_handler(event):
    welcome_message = (
        "🎙️ **Welcome to TikTok TTS Bot!** 🤖\n\n"
        "Transform your text into natural-sounding speech with 45+ voices!\n\n"
        "**How to use:**\n"
        "1️⃣ Send me any text message\n"
        "2️⃣ Choose from our collection of voices\n"
        "3️⃣ Receive your audio file instantly\n\n"
        "💡 **Tip:** Keep messages under 300 characters for best results\n\n"
        "📚 Use /help for more information"
    )
    buttons = [
        [Button.inline("🎯 Quick Start Guide", data=b"help")],
        [Button.url("⭐ Source Code", url="https://github.com/Harshit-shrivastav/TikTok-TTS-Bot")]
    ]
    await event.reply(welcome_message, buttons=buttons)

@client.on(events.NewMessage(pattern='/help'))
async def help_handler(event):
    help_message = (
        "📖 **TikTok TTS Bot - User Guide**\n\n"
        "**Available Commands:**\n"
        "• /start - Start the bot\n"
        "• /help - Show this help message\n"
        "• /voices - Browse voice categories\n\n"
        "**How to create audio:**\n"
        "1. Send any text message (max 300 characters)\n"
        "2. Browse and select your preferred voice\n"
        "3. Wait for audio generation (usually 2-5 seconds)\n"
        "4. Download and enjoy your audio!\n\n"
        "**Voice Categories:**\n"
        "🇺🇸 English (US, UK, AU)\n"
        "🌍 International (French, German, Spanish, Portuguese, etc.)\n"
        "🎭 Characters (Ghostface, Chewbacca, Stitch, etc.)\n"
        "🎵 Singing Voices\n\n"
        "💡 **Pro Tips:**\n"
        "• Shorter texts produce better quality\n"
        "• Try different voices for variety\n"
        "• Special characters may affect pronunciation\n\n"
        "❓ Need more help? Contact the developer!"
    )
    await event.reply(help_message)

@client.on(events.NewMessage(pattern='/voices'))
async def voices_handler(event):
    category_message = (
        "🎭 **Voice Categories** 🎭\n\n"
        "Choose a category to explore:\n"
    )
    buttons = [
        [Button.inline("🇺🇸 English Voices", data=b"cat_english")],
        [Button.inline("🌍 International", data=b"cat_international")],
        [Button.inline("🎬 Character Voices", data=b"cat_characters")],
        [Button.inline("🎵 Singing Voices", data=b"cat_singing")],
        [Button.inline("📋 All Voices", data=b"cat_all")]
    ]
    await event.reply(category_message, buttons=buttons)

@client.on(events.NewMessage(func=lambda e: e.is_private and not e.text.startswith('/'), pattern=r'(?!^/).*'))
async def text_input_handler(event):
    user_id = event.sender_id
    text = event.text
    text_length = len(text.encode('utf-8'))

    # Check text length and provide feedback
    if text_length > TEXT_BYTE_LIMIT:
        await event.reply(
            f"❌ **Text too long!**\n\n"
            f"Your text: {text_length} characters\n"
            f"Maximum: {TEXT_BYTE_LIMIT} characters\n"
            f"Please shorten by: {text_length - TEXT_BYTE_LIMIT} characters\n\n"
            f"💡 Tip: Try breaking it into multiple messages!"
        )
        return

    user_text[user_id] = text

    # Calculate character usage percentage
    usage_percentage = (text_length / TEXT_BYTE_LIMIT) * 100
    usage_bar = "🟢" if usage_percentage < 70 else "🟡" if usage_percentage < 90 else "🟠"

    confirmation_message = (
        f"✅ **Text Received!**\n\n"
        f"📝 Your text: \"{text}\"\n\n"
        f"{usage_bar} Character count: {text_length}/{TEXT_BYTE_LIMIT} ({usage_percentage:.0f}%)\n\n"
        f"🎙️ **Now select a voice:**\n"
        f"(Scroll through all options or use /voices for categories)"
    )

    # Create organized voice buttons with emojis
    voice_buttons = []

    # Group voices with better visual organization
    for i, voice_label in enumerate(voices_list, start=1):
        # Add emoji based on voice type
        if "English" in voice_label:
            emoji = "🇺🇸" if "US" in voice_label else "🇬🇧" if "UK" in voice_label else "🇦🇺"
        elif "French" in voice_label:
            emoji = "🇫🇷"
        elif "German" in voice_label:
            emoji = "🇩🇪"
        elif "Spanish" in voice_label:
            emoji = "🇪🇸"
        elif "Portuguese" in voice_label:
            emoji = "🇧🇷"
        elif "Indonesian" in voice_label:
            emoji = "🇮🇩"
        elif "Japanese" in voice_label:
            emoji = "🇯🇵"
        elif "Korean" in voice_label:
            emoji = "🇰🇷"
        elif "Characters" in voice_label:
            emoji = "🎭"
        elif "Singing" in voice_label:
            emoji = "🎵"
        else:
            emoji = "🎙️"

        button_text = f"{emoji} {voice_label.split('. ', 1)[1] if '. ' in voice_label else voice_label}"
        voice_buttons.append([Button.inline(button_text, data=str(i).encode())])

    await event.reply(confirmation_message, buttons=voice_buttons)

@client.on(events.CallbackQuery())
async def callback_handler(event):
    user_id = event.sender_id
    data = event.data.decode()

    # Handle help button
    if data == "help":
        help_message = (
            "📖 **Quick Start Guide**\n\n"
            "1️⃣ Send me any text (up to 300 characters)\n"
            "2️⃣ Choose a voice from the list\n"
            "3️⃣ Receive your audio file\n\n"
            "Use /help for detailed instructions!"
        )
        await event.answer("Opening Quick Start Guide...", alert=False)
        await event.respond(help_message)
        return

    # Handle voice category selection
    if data.startswith("cat_"):
        category = data.replace("cat_", "")
        await event.answer(f"Loading {category} voices...", alert=False)

        # Filter voices by category
        if category == "english":
            filtered_voices = [(i+1, v) for i, v in enumerate(voices_list) if "English" in v]
            title = "🇺🇸 English Voices"
        elif category == "international":
            filtered_voices = [(i+1, v) for i, v in enumerate(voices_list) if any(lang in v for lang in ["French", "German", "Spanish", "Portuguese", "Indonesian", "Japanese", "Korean"])]
            title = "🌍 International Voices"
        elif category == "characters":
            filtered_voices = [(i+1, v) for i, v in enumerate(voices_list) if "Characters" in v]
            title = "🎬 Character Voices"
        elif category == "singing":
            filtered_voices = [(i+1, v) for i, v in enumerate(voices_list) if "Singing" in v]
            title = "🎵 Singing Voices"
        else:  # all
            filtered_voices = [(i+1, v) for i, v in enumerate(voices_list)]
            title = "📋 All Voices"

        buttons = []
        for idx, voice_label in filtered_voices:
            # Add emoji based on voice type
            if "English" in voice_label:
                emoji = "🇺🇸" if "US" in voice_label else "🇬🇧" if "UK" in voice_label else "🇦🇺"
            elif "French" in voice_label:
                emoji = "🇫🇷"
            elif "German" in voice_label:
                emoji = "🇩🇪"
            elif "Spanish" in voice_label:
                emoji = "🇪🇸"
            elif "Portuguese" in voice_label:
                emoji = "🇧🇷"
            elif "Indonesian" in voice_label:
                emoji = "🇮🇩"
            elif "Japanese" in voice_label:
                emoji = "🇯🇵"
            elif "Korean" in voice_label:
                emoji = "🇰🇷"
            elif "Characters" in voice_label:
                emoji = "🎭"
            elif "Singing" in voice_label:
                emoji = "🎵"
            else:
                emoji = "🎙️"

            button_text = f"{emoji} {voice_label.split('. ', 1)[1] if '. ' in voice_label else voice_label}"
            buttons.append([Button.inline(button_text, data=str(idx).encode())])

        await event.respond(f"{title}\n\nSelect a voice:", buttons=buttons)
        return

    # Handle voice selection
    selected_voice_id = data

    # Get voice name for display
    try:
        voice_idx = int(selected_voice_id) - 1
        voice_name = voices_list[voice_idx].split('. ', 1)[1] if '. ' in voices_list[voice_idx] else voices_list[voice_idx]
    except:
        voice_name = "Selected voice"

    await event.answer(f"✓ {voice_name}", alert=False)

    if user_id in user_text:
        text = user_text[user_id]
        if len(text.encode('utf-8')) > TEXT_BYTE_LIMIT:
            await event.respond(
                f"❌ **Error: Text too long**\n\n"
                f"Text must not exceed {TEXT_BYTE_LIMIT} characters.\n"
                f"Please send a shorter message and try again."
            )
            return

        # Send loading message
        loading_msg = await event.respond(
            "⏳ **Generating your audio...**\n\n"
            f"🎙️ Voice: {voice_name}\n"
            f"📝 Text: \"{text[:50]}{'...' if len(text) > 50 else ''}\"\n\n"
            "⏱️ This usually takes 2-5 seconds..."
        )

        # Get the actual voice ID from the map
        voice_id = voices_map.get(selected_voice_id, selected_voice_id)
        audio_data = generate_audio(text, voice_id)

        if audio_data:
            audio_file = io.BytesIO(audio_data)
            audio_file.name = f"tts_audio.{AUDIO_FORMAT}"

            # Send success message with audio
            await client.send_file(
                event.chat_id,
                audio_file,
                caption=(
                    f"✅ **Audio Generated Successfully!**\n\n"
                    f"🎙️ Voice: {voice_name}\n"
                    f"📝 Text: \"{text}\"\n"
                    f"📊 Size: {len(audio_data) / 1024:.1f} KB\n\n"
                    f"💡 Send another message to create more audio!"
                )
            )

            # Delete loading message
            await loading_msg.delete()
        else:
            await loading_msg.edit(
                "❌ **Audio generation failed**\n\n"
                "Possible reasons:\n"
                "• TikTok TTS service is temporarily unavailable\n"
                "• Network connection issue\n"
                "• Invalid text format\n\n"
                "💡 Please try again in a moment or try a different voice."
            )
    else:
        await event.respond(
            "❌ **No text found**\n\n"
            "Please send a text message first, then select a voice.\n\n"
            "💡 Tip: Use /start to see how to use this bot!"
        )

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
