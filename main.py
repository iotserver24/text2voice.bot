import io
import re
from os import environ
from telethon import TelegramClient, events, Button
from functions import *

# Telegram Configuration
API_ID = environ.get('API_ID')
API_HASH = environ.get('API_HASH')
BOT_TOKEN = environ.get('BOT_TOKEN')

TEXT_BYTE_LIMIT = 300
AUDIO_FORMAT = 'mp3'

client = TelegramClient('tiktok_tts_bot', API_ID, API_HASH).start(bot_token=BOT_TOKEN)

# User session storage
user_text = {}
user_settings = {}  # Store speed, pitch, and other settings per user

@client.on(events.NewMessage(pattern='/start'))
async def start_handler(event):
    await event.reply(
        '🎙️ *Welcome to the Enhanced TTS Bot!*\n\n'
        'I can convert text to speech using multiple providers:\n'
        '• TikTok TTS (45+ voices)\n'
        '• Google Cloud TTS (if configured)\n'
        '• Azure Speech Services (if configured)\n\n'
        '*Commands:*\n'
        '/settings - Adjust speech rate and pitch\n'
        '/preview - Preview voice before conversion\n'
        '/help - Show all commands\n\n'
        'Just send me any text to get started!',
        buttons=[
            [Button.inline("⚙️ Settings", data="settings")],
            [Button.url("Source Code", url="https://github.com/Harshit-shrivastav/TikTok-TTS-Bot")]
        ]
    )

@client.on(events.NewMessage(pattern='/settings'))
async def settings_handler(event):
    user_id = event.sender_id
    settings = user_settings.get(user_id, {'speed': 1.0, 'pitch': 0.0})

    await event.reply(
        f'⚙️ *Speech Settings*\n\n'
        f'🔊 *Speed*: {settings["speed"]:.1f}x\n'
        f'🎵 *Pitch*: {settings["pitch"]:+.1f}st\n\n'
        'Adjust your speech settings:',
        buttons=[
            [Button.inline("🐢 Slower", data="speed_down"), Button.inline("🐇 Faster", data="speed_up")],
            [Button.inline("🎶 Lower Pitch", data="pitch_down"), Button.inline("🎼 Higher Pitch", data="pitch_up")],
            [Button.inline("🔄 Reset", data="reset_settings")]
        ]
    )

@client.on(events.NewMessage(pattern='/help'))
async def help_handler(event):
    await event.reply(
        '🤖 *Help & Features*\n\n'
        '*Basic Usage:*\n'
        '1. Send any text to convert to speech\n'
        '2. Choose a voice from the options\n'
        '3. Receive your audio file\n\n'
        '*Advanced Features:*\n'
        '• Multiple TTS providers (TikTok, Google, Azure)\n'
        '• 60+ voice options in 15+ languages\n'
        '• Adjustable speech rate and pitch\n'
        '• Voice preview functionality\n'
        '• SSML support for fine control\n\n'
        '*Commands:*\n'
        '/start - Start the bot\n'
        '/settings - Adjust speech parameters\n'
        '/preview - Preview a voice\n'
        '/help - Show this help\n\n'
        '*SSML Support:*\n'
        'You can use SSML tags like:\n'
        '`<speak><prosody rate="1.2">Fast text</prosody></speak>`\n'
        '`<speak><emphasis>Important</emphasis> text</speak>`'
    )

def get_user_settings(user_id):
    """Get user settings with defaults"""
    return user_settings.get(user_id, {'speed': 1.0, 'pitch': 0.0})

def update_user_setting(user_id, key, value):
    """Update a specific user setting"""
    if user_id not in user_settings:
        user_settings[user_id] = {'speed': 1.0, 'pitch': 0.0}
    user_settings[user_id][key] = value

@client.on(events.NewMessage(func=lambda e: e.is_private and not e.text.startswith('/'), pattern=r'(?!^/).*'))
async def text_input_handler(event):
    user_id = event.sender_id
    text = event.text

    # Check if text is SSML
    is_ssml = text.strip().startswith('<speak>')
    if is_ssml:
        # Extract text from SSML for display
        import re
        clean_text = re.sub(r'<[^>]+>', '', text)[:100]
        if len(clean_text) < len(text):
            clean_text += "..."
    else:
        clean_text = text

    user_text[user_id] = text

    # Create voice buttons with preview option
    voice_buttons = []

    # Add provider sections
    voice_buttons.append([Button.inline("🎵 TikTok Voices", data="cat_tiktok")])
    voice_buttons.append([Button.inline("🔊 Google Voices", data="cat_google")])
    voice_buttons.append([Button.inline("💎 Azure Voices", data="cat_azure")])

    await event.reply(
        f'📝 *Your Input*: "{clean_text}"\n\n'
        f'{"🎭 SSML detected!" if is_ssml else ""}\n'
        f'Choose a voice provider:',
        buttons=voice_buttons
    )

@client.on(events.CallbackQuery())
async def callback_handler(event):
    user_id = event.sender_id
    data = event.data.decode()

    # Handle settings callbacks
    if data == "settings":
        await settings_handler(event)
        return
    elif data == "speed_down":
        settings = get_user_settings(user_id)
        new_speed = max(0.5, settings['speed'] - 0.1)
        update_user_setting(user_id, 'speed', new_speed)
        await event.answer(f"Speed: {new_speed:.1f}x")
        await settings_handler(event)
        return
    elif data == "speed_up":
        settings = get_user_settings(user_id)
        new_speed = min(2.0, settings['speed'] + 0.1)
        update_user_setting(user_id, 'speed', new_speed)
        await event.answer(f"Speed: {new_speed:.1f}x")
        await settings_handler(event)
        return
    elif data == "pitch_down":
        settings = get_user_settings(user_id)
        new_pitch = max(-12.0, settings['pitch'] - 1.0)
        update_user_setting(user_id, 'pitch', new_pitch)
        await event.answer(f"Pitch: {new_pitch:+.1f}st")
        await settings_handler(event)
        return
    elif data == "pitch_up":
        settings = get_user_settings(user_id)
        new_pitch = min(12.0, settings['pitch'] + 1.0)
        update_user_setting(user_id, 'pitch', new_pitch)
        await event.answer(f"Pitch: {new_pitch:+.1f}st")
        await settings_handler(event)
        return
    elif data == "reset_settings":
        user_settings[user_id] = {'speed': 1.0, 'pitch': 0.0}
        await event.answer("Settings reset to default")
        await settings_handler(event)
        return

    # Handle voice category selection
    elif data.startswith("cat_"):
        provider = data.split("_")[1]
        await show_voices_for_provider(event, provider)
        return

    # Handle voice preview
    elif data.startswith("preview_"):
        voice_id = data[8:]  # Remove "preview_" prefix
        await handle_voice_preview(event, voice_id)
        return

    # Handle voice selection
    else:
        await handle_voice_selection(event, data)

async def show_voices_for_provider(event, provider):
    """Show voices for the selected provider"""
    voice_buttons = []

    if provider == "tiktok":
        # Show first 10 TikTok voices with preview
        for i in range(0, min(10, len(voices_list)), 2):
            chunk = voices_list[i:i + 2]
            row = []
            for j, voice_label in enumerate(chunk):
                idx = str(i + j + 1)
                row.append(Button.inline(voice_label, data=f"voice_{idx}"))
            voice_buttons.append(row)

        # Add back button
        voice_buttons.append([Button.inline("⬅️ Back", data="back")])

    elif provider == "google":
        # Show Google voices
        for i, (voice_id, voice_label) in enumerate(google_voices.items()):
            if i % 2 == 0:
                voice_buttons.append([])
            row_idx = len(voice_buttons) - 1
            voice_buttons[row_idx].append(
                Button.inline(voice_label, data=f"voice_google:{voice_id}")
            )

        voice_buttons.append([Button.inline("⬅️ Back", data="back")])

    elif provider == "azure":
        # Show Azure voices
        for i, (voice_id, voice_label) in enumerate(azure_voices.items()):
            if i % 2 == 0:
                voice_buttons.append([])
            row_idx = len(voice_buttons) - 1
            voice_buttons[row_idx].append(
                Button.inline(voice_label, data=f"voice_azure:{voice_id}")
            )

        voice_buttons.append([Button.inline("⬅️ Back", data="back")])

    # Add preview button for first voice
    if provider == "tiktok" and len(voices_list) > 0:
        voice_buttons.insert(0, [Button.inline("🎧 Preview First Voice", data="preview_1")])

    await event.edit(f"🎵 Choose a {provider.title()} voice:", buttons=voice_buttons)

async def handle_voice_preview(event, voice_id):
    """Generate and send voice preview"""
    await event.answer("Generating preview...")

    audio_data = preview_voice(voice_id)
    if audio_data:
        audio_file = io.BytesIO(audio_data)
        audio_file.name = f"preview.{AUDIO_FORMAT}"
        await client.send_file(event.chat_id, audio_file, caption="🎧 Voice preview")
    else:
        await event.reply("❌ Failed to generate preview. The voice provider might be unavailable.")

async def handle_voice_selection(event, voice_data):
    """Handle voice selection and generate audio"""
    user_id = event.sender_id

    if user_id not in user_text:
        await event.reply("❌ No text entered. Please send text first.")
        return

    text = user_text[user_id]

    # Parse voice data
    if voice_data.startswith("voice_"):
        voice_id = voice_data[6:]  # Remove "voice_" prefix
    else:
        voice_id = voice_data

    # Check text length
    if len(text.encode('utf-8')) > TEXT_BYTE_LIMIT:
        await event.reply(f"❌ Text must not be over {TEXT_BYTE_LIMIT} UTF-8 characters.")
        return

    await event.answer(f"Generating audio with selected voice...")

    # Get user settings
    settings = get_user_settings(user_id)

    # Generate audio with settings
    audio_data = generate_audio(text, voice_id, speed=settings['speed'], pitch=settings['pitch'])

    if audio_data:
        audio_file = io.BytesIO(audio_data)
        audio_file.name = f"audio.{AUDIO_FORMAT}"

        # Send audio with caption
        caption = f"🎵 *Voice*: {voice_id}"
        if settings['speed'] != 1.0 or settings['pitch'] != 0.0:
            caption += f"\n⚙️ Speed: {settings['speed']:.1f}x | Pitch: {settings['pitch']:+.1f}st"

        await client.send_file(event.chat_id, audio_file, caption=caption)
    else:
        await event.reply("❌ Failed to generate audio. Please try again or select a different voice.")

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
