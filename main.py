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
user_state = {}

@client.on(events.NewMessage(pattern='/start'))
async def start_handler(event):
    welcome_message = (
        "🎙️ **Welcome to TikTok TTS Bot!** 🤖\n\n"
        "Transform your text into amazing voice messages with 45+ voices!\n\n"
        "**How to use:**\n"
        "1️⃣ Send me any text (up to 300 characters)\n"
        "2️⃣ Choose from our wide selection of voices\n"
        "3️⃣ Receive your audio file instantly!\n\n"
        "**Available Commands:**\n"
        "• /start - Show this welcome message\n"
        "• /help - Get detailed instructions\n"
        "• /voices - Browse all available voices\n\n"
        "Ready to get started? Just send me some text! ✨"
    )
    buttons = [
        [Button.inline("🎤 Browse Voices", b"browse_voices")],
        [Button.url("⭐ Source Code", url="https://github.com/Harshit-shrivastav/TikTok-TTS-Bot")]
    ]
    await event.reply(welcome_message, buttons=buttons)

@client.on(events.NewMessage(pattern='/help'))
async def help_handler(event):
    help_message = (
        "📖 **Help & Instructions** 📖\n\n"
        "**🎯 How to Use:**\n"
        "1️⃣ Send me any text message (up to 300 characters)\n"
        "2️⃣ I'll show you a character counter and ask you to select a voice category\n"
        "3️⃣ Choose from English, Other Languages, Characters, or Singing voices\n"
        "4️⃣ Select your preferred voice from the list\n"
        "5️⃣ Wait a moment while I generate your audio\n"
        "6️⃣ Download and enjoy your audio file!\n\n"
        "**📋 Available Commands:**\n"
        "• /start - Welcome message and quick start\n"
        "• /help - Show this help message\n"
        "• /voices - Browse all available voices\n\n"
        "**🎤 Voice Categories:**\n"
        "• 🇬🇧 **English** - 9 voices (US, UK, Australian accents)\n"
        "• 🌍 **Languages** - 15 voices (French, German, Spanish, Portuguese, Indonesian, Japanese, Korean)\n"
        "• 🎭 **Characters** - 6 voices (Movie and game characters)\n"
        "• 🎵 **Singing** - 8 voices (Various singing styles)\n\n"
        "**💡 Tips:**\n"
        "• Keep text under 300 characters for best results\n"
        "• Use punctuation for natural pauses\n"
        "• Try different voices to find your favorite!\n"
        "• Special characters work with most voices\n\n"
        "**❓ Need Support?**\n"
        "Check out our GitHub repository for updates and support!"
    )
    buttons = [
        [Button.inline("🎤 Browse Voices", b"browse_voices")],
        [Button.url("⭐ GitHub Repo", url="https://github.com/Harshit-shrivastav/TikTok-TTS-Bot")],
        [Button.inline("🔙 Back to Menu", b"back_to_menu")]
    ]
    await event.reply(help_message, buttons=buttons)

@client.on(events.NewMessage(pattern='/voices'))
async def voices_handler(event):
    voices_detail = (
        "🎤 **Complete Voice List** 🎤\n\n"
        "**🇬🇧 English Voices (9):**\n"
        "• English US - Female\n"
        "• English US - Male 1, 2, 3, 4\n"
        "• English UK - Male 1, 2\n"
        "• English AU - Female, Male\n\n"
        "**🌍 Other Languages (15):**\n"
        "• French - Male 1, 2\n"
        "• German - Female, Male\n"
        "• Spanish - Male\n"
        "• Spanish MX - Male 1, 2 | Female 1, 2, 3\n"
        "• Portuguese BR - Female 2, 3 | Male\n"
        "• Indonesian - Female\n"
        "• Japanese - Female 1, 2, 3 | Male\n"
        "• Korean - Male 1, 2 | Female\n\n"
        "**🎭 Character Voices (6):**\n"
        "• Ghostface (Scream)\n"
        "• Chewbacca (Star Wars)\n"
        "• C3PO (Star Wars)\n"
        "• Stitch (Lilo & Stitch)\n"
        "• Stormtrooper (Star Wars)\n"
        "• Rocket (Guardians of the Galaxy)\n\n"
        "**🎵 Singing Voices (8):**\n"
        "• Alto, Tenor\n"
        "• Sunshine Soon, Warmy Breeze\n"
        "• Glorious, It Goes Up\n"
        "• Chipmunk, Dramatic\n\n"
        "📝 **Send me text to try any voice!**"
    )
    buttons = [
        [Button.inline("✍️ Send Text Now", b"send_text_prompt")],
        [Button.inline("🔙 Back to Menu", b"back_to_menu")]
    ]
    await event.reply(voices_detail, buttons=buttons)

@client.on(events.NewMessage(func=lambda e: e.is_private and not e.text.startswith('/'), pattern=r'(?!^/).*'))
async def text_input_handler(event):
    user_id = event.sender_id
    text = event.text

    # Check text length
    text_length = len(text.encode('utf-8'))
    if text_length > TEXT_BYTE_LIMIT:
        error_message = (
            "❌ **Text Too Long!**\n\n"
            f"Your text is **{text_length}** characters\n"
            f"Maximum allowed: **{TEXT_BYTE_LIMIT}** characters\n\n"
            f"Please shorten your text by **{text_length - TEXT_BYTE_LIMIT}** characters and try again."
        )
        await event.reply(error_message)
        return

    user_text[user_id] = text
    user_state[user_id] = {'page': 0}

    # Display text preview with character count
    remaining = TEXT_BYTE_LIMIT - text_length
    preview_message = (
        f"✅ **Text Received!**\n\n"
        f"📝 *Your text:*\n"
        f"```{text[:100]}{'...' if len(text) > 100 else ''}```\n\n"
        f"📊 **Character Count:** {text_length}/{TEXT_BYTE_LIMIT}\n"
        f"💚 Remaining: {remaining} characters\n\n"
        f"👇 **Now, select a voice category:**"
    )

    category_buttons = [
        [Button.inline("🇬🇧 English Voices", b"cat_english"), Button.inline("🌍 Other Languages", b"cat_languages")],
        [Button.inline("🎭 Character Voices", b"cat_characters"), Button.inline("🎵 Singing Voices", b"cat_singing")],
        [Button.inline("📋 View All Voices", b"cat_all")],
        [Button.inline("🔙 Cancel", b"cancel")]
    ]

    await event.reply(preview_message, buttons=category_buttons)

def get_voice_category_buttons(category, page=0):
    """Get voice buttons for a specific category with pagination"""
    if category == "english":
        voices = [(i, v) for i, v in enumerate(voices_list[:9], 1)]  # English voices 1-9
        title = "🇬🇧 **English Voices**"
    elif category == "languages":
        voices = [(i, v) for i, v in enumerate(voices_list[9:24], 10)]  # French, German, Spanish, Portuguese, Indonesian
        title = "🌍 **Other Languages**"
    elif category == "characters":
        voices = [(i, v) for i, v in enumerate(voices_list[31:37], 32)]  # Character voices
        title = "🎭 **Character Voices**"
    elif category == "singing":
        voices = [(i, v) for i, v in enumerate(voices_list[37:45], 38)]  # Singing voices
        title = "🎵 **Singing Voices**"
    else:  # all
        voices = [(i, v) for i, v in enumerate(voices_list, 1)]
        title = "📋 **All Voices**"

    # Pagination - 8 voices per page
    per_page = 8
    total_pages = (len(voices) + per_page - 1) // per_page
    start = page * per_page
    end = start + per_page
    page_voices = voices[start:end]

    buttons = []
    for i in range(0, len(page_voices), 2):
        row = []
        for idx, voice_text in page_voices[i:i+2]:
            # Clean voice label for button
            label = voice_text.split('. ', 1)[1][:35]  # Remove number, limit length
            row.append(Button.inline(label, data=f"voice_{idx}".encode()))
        buttons.append(row)

    # Navigation buttons
    nav_row = []
    if page > 0:
        nav_row.append(Button.inline("⬅️ Previous", data=f"page_{category}_{page-1}".encode()))
    if page < total_pages - 1:
        nav_row.append(Button.inline("➡️ Next", data=f"page_{category}_{page+1}".encode()))
    if nav_row:
        buttons.append(nav_row)

    buttons.append([Button.inline("🔙 Back to Categories", b"back_to_categories")])

    message = f"{title}\n\n📄 Page {page + 1}/{total_pages}\n\n👇 Select a voice:"
    return message, buttons


@client.on(events.CallbackQuery())
async def voice_selection_handler(event):
    user_id = event.sender_id
    data = event.data.decode()

    # Handle category selection
    if data.startswith("cat_"):
        category = data.replace("cat_", "")
        if category == "cancel":
            await event.edit("❌ Operation cancelled. Send me text to start again!")
            return

        message, buttons = get_voice_category_buttons(category, 0)
        await event.edit(message, buttons=buttons)
        return

    # Handle pagination
    if data.startswith("page_"):
        parts = data.split("_")
        category = parts[1]
        page = int(parts[2])
        message, buttons = get_voice_category_buttons(category, page)
        await event.edit(message, buttons=buttons)
        return

    # Handle back to categories
    if data == "back_to_categories":
        if user_id in user_text:
            text = user_text[user_id]
            text_length = len(text.encode('utf-8'))
            remaining = TEXT_BYTE_LIMIT - text_length
            preview_message = (
                f"✅ **Text Received!**\n\n"
                f"📝 *Your text:*\n"
                f"```{text[:100]}{'...' if len(text) > 100 else ''}```\n\n"
                f"📊 **Character Count:** {text_length}/{TEXT_BYTE_LIMIT}\n"
                f"💚 Remaining: {remaining} characters\n\n"
                f"👇 **Now, select a voice category:**"
            )
            category_buttons = [
                [Button.inline("🇬🇧 English Voices", b"cat_english"), Button.inline("🌍 Other Languages", b"cat_languages")],
                [Button.inline("🎭 Character Voices", b"cat_characters"), Button.inline("🎵 Singing Voices", b"cat_singing")],
                [Button.inline("📋 View All Voices", b"cat_all")],
                [Button.inline("🔙 Cancel", b"cat_cancel")]
            ]
            await event.edit(preview_message, buttons=category_buttons)
        return

    # Handle browse voices from start menu
    if data == "browse_voices":
        voices_info = (
            "🎤 **Available Voice Categories:**\n\n"
            "🇬🇧 **English:** 9 voices (US, UK, AU)\n"
            "🌍 **Languages:** 15 voices (French, German, Spanish, Portuguese, Indonesian, Japanese, Korean)\n"
            "🎭 **Characters:** 6 voices (Ghostface, Chewbacca, C3PO, Stitch, Stormtrooper, Rocket)\n"
            "🎵 **Singing:** 8 voices (Various singing styles)\n\n"
            "**Total: 45+ unique voices!**\n\n"
            "Send me any text to get started! 🚀"
        )
        await event.edit(voices_info, buttons=[
            [Button.inline("🔙 Back to Menu", b"back_to_menu")]
        ])
        return

    # Handle send text prompt
    if data == "send_text_prompt":
        prompt_message = (
            "✍️ **Ready to Create Audio!**\n\n"
            "Simply type or paste your text message below.\n\n"
            "**Remember:**\n"
            "• Maximum 300 characters\n"
            "• Use punctuation for natural pauses\n"
            "• Most special characters are supported\n\n"
            "💡 **Example texts to try:**\n"
            "• \"Hello! Welcome to our channel.\"\n"
            "• \"Don't forget to like and subscribe!\"\n"
            "• \"This is an amazing text to speech bot!\"\n\n"
            "👇 Send your text now!"
        )
        await event.edit(prompt_message, buttons=[
            [Button.inline("🔙 Back to Menu", b"back_to_menu")]
        ])
        return

    # Handle back to menu
    if data == "back_to_menu":
        welcome_message = (
            "🎙️ **Welcome to TikTok TTS Bot!** 🤖\n\n"
            "Transform your text into amazing voice messages with 45+ voices!\n\n"
            "**How to use:**\n"
            "1️⃣ Send me any text (up to 300 characters)\n"
            "2️⃣ Choose from our wide selection of voices\n"
            "3️⃣ Receive your audio file instantly!\n\n"
            "**Available Commands:**\n"
            "• /start - Show this welcome message\n"
            "• /help - Get detailed instructions\n"
            "• /voices - Browse all available voices\n\n"
            "Ready to get started? Just send me some text! ✨"
        )
        buttons = [
            [Button.inline("🎤 Browse Voices", b"browse_voices")],
            [Button.url("⭐ Source Code", url="https://github.com/Harshit-shrivastav/TikTok-TTS-Bot")]
        ]
        await event.edit(welcome_message, buttons=buttons)
        return

    # Handle voice selection
    if data.startswith("voice_"):
        voice_num = data.replace("voice_", "")
        selected_voice = voices_map.get(voice_num)

        if not selected_voice:
            await event.answer("❌ Invalid voice selection!", alert=True)
            return

        await event.answer("⏳ Generating audio...", alert=False)

        if user_id in user_text:
            text = user_text[user_id]

            # Show loading message
            loading_msg = await event.respond(
                "🔄 **Generating your audio...**\n\n"
                f"🎤 Voice: {voices_list[int(voice_num) - 1].split('. ', 1)[1]}\n"
                "⏳ Please wait..."
            )

            try:
                audio_data = generate_audio(text, selected_voice)
                if audio_data:
                    audio_file = io.BytesIO(audio_data)
                    audio_file.name = f"tts_audio.{AUDIO_FORMAT}"

                    # Send audio with success message
                    success_message = (
                        f"✅ **Audio Generated Successfully!**\n\n"
                        f"🎤 Voice: {voices_list[int(voice_num) - 1].split('. ', 1)[1]}\n"
                        f"📝 Text: {text[:50]}{'...' if len(text) > 50 else ''}\n\n"
                        "🎧 Enjoy your audio!"
                    )

                    await client.send_file(
                        event.chat_id,
                        audio_file,
                        caption=success_message,
                        attributes=None
                    )

                    # Delete loading message
                    await loading_msg.delete()

                    # Prompt for next action
                    await event.respond(
                        "✨ **Want to create more?**\n\n"
                        "Just send me another text message! 🚀",
                        buttons=[[Button.inline("🎤 Browse Voices Again", b"browse_voices")]]
                    )
                else:
                    await loading_msg.edit(
                        "❌ **Audio Generation Failed**\n\n"
                        "Sorry, I couldn't generate the audio. This might be due to:\n"
                        "• Service temporarily unavailable\n"
                        "• Network connection issues\n"
                        "• Invalid text characters\n\n"
                        "Please try again in a moment! 🔄"
                    )
            except Exception as e:
                await loading_msg.edit(
                    f"❌ **Error Occurred**\n\n"
                    f"An unexpected error happened: {str(e)}\n\n"
                    "Please try again or contact support."
                )
        else:
            await event.answer("❌ No text found. Please send text first!", alert=True)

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
