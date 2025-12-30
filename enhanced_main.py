import io
import asyncio
from os import environ
from telethon import TelegramClient, events, Button
from config import config
from enhanced_functions import TTSManager
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.get('logging.level', 'INFO')),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.get('logging.file', 'bot.log')),
        logging.StreamHandler()
    ] if config.get('logging.console') else [logging.FileHandler(config.get('logging.file', 'bot.log'))]
)

logger = logging.getLogger(__name__)

# Get credentials from config
API_ID = config.get('telegram.api_id')
API_HASH = config.get('telegram.api_hash')
BOT_TOKEN = config.get('telegram.bot_token')

TEXT_BYTE_LIMIT = config.get('tts.text_byte_limit', 300)
AUDIO_FORMAT = config.get('tts.audio_format', 'mp3')

# Validate configuration
if not all([API_ID, API_HASH, BOT_TOKEN]):
    logger.error("Missing Telegram configuration. Please set TELEGRAM_API_ID, TELEGRAM_API_HASH, and TELEGRAM_BOT_TOKEN")
    exit(1)

# Initialize Telegram client
client = TelegramClient('enhanced_tts_bot', API_ID, API_HASH).start(bot_token=BOT_TOKEN)

# Initialize TTS Manager
tts_manager = TTSManager(config.config)

# User session data
user_sessions = {}  # Stores user text, selected provider, speed, etc.

@client.on(events.NewMessage(pattern='/start'))
async def start_handler(event):
    """Enhanced start handler with multiple providers"""
    available_providers = tts_manager.get_available_providers()
    current_provider = tts_manager.get_provider().name

    welcome_message = (
        "🤖 **Enhanced TTS Bot**\n\n"
        "I can convert text to speech using multiple providers!\n\n"
        f"**Current Provider:** {current_provider}\n"
        f"**Available Providers:** {', '.join(available_providers)}\n\n"
        "**Commands:**\n"
        "/provider - Switch TTS provider\n"
        "/voices - Show available voices\n"
        "/speed - Set speech speed\n"
        "/preview <voice> - Preview a voice\n"
        "/help - Show all commands\n\n"
        "Just send me any text to get started!"
    )

    buttons = [
        [Button.inline("🔄 Switch Provider", data=b"switch_provider")],
        [Button.inline("🎤 Show Voices", data=b"show_voices")],
        [Button.url("📚 Source Code", url="https://github.com/Harshit-shrivastav/TikTok-TTS-Bot")]
    ]

    await event.reply(welcome_message, buttons=buttons)

@client.on(events.NewMessage(pattern='/provider'))
async def provider_handler(event):
    """Handle TTS provider switching"""
    available_providers = tts_manager.get_available_providers()
    current_provider = tts_manager.get_provider().name

    message = f"**Available TTS Providers:**\n\n"
    for provider in available_providers:
        status = "✅ Current" if provider == current_provider else "○ Available"
        message += f"• **{provider.capitalize()}** - {status}\n"

    message += f"\n**Current:** {current_provider}\n\n"
    message += "Click a button to switch provider:"

    buttons = []
    for i, provider in enumerate(available_providers):
        if i % 2 == 0:
            buttons.append([])
        buttons[-1].append(Button.inline(provider.capitalize(), data=f"provider_{provider}".encode()))

    await event.reply(message, buttons=buttons)

@client.on(events.NewMessage(pattern='/voices'))
async def voices_handler(event):
    """Show available voices for current provider"""
    current_provider = tts_manager.get_provider().name
    voices_list = tts_manager.get_current_voices_list()

    if not voices_list:
        await event.reply("No voices available for current provider.")
        return

    message = f"**Available Voices for {current_provider}:**\n\n"

    # Group voices for better readability
    for i in range(0, min(len(voices_list), 20), 5):  # Show first 20 voices
        chunk = voices_list[i:i+5]
        message += "\n".join(chunk) + "\n\n"

    if len(voices_list) > 20:
        message += f"... and {len(voices_list) - 20} more voices"

    await event.reply(message)

@client.on(events.NewMessage(pattern='/speed'))
async def speed_handler(event):
    """Handle speed setting"""
    user_id = event.sender_id

    if user_id not in user_sessions:
        user_sessions[user_id] = {}

    current_speed = user_sessions[user_id].get('speed', 1.0)
    await event.reply(f"**Current Speed:** {current_speed}\n\n"
                     "Send a number between 0.5 and 2.0 to set speed:\n"
                     "• 0.5 = Very Slow\n"
                     "• 1.0 = Normal\n"
                     "• 1.5 = Fast\n"
                     "• 2.0 = Very Fast")

@client.on(events.NewMessage(pattern='/preview'))
async def preview_handler(event):
    """Handle voice preview"""
    parts = event.text.split()
    if len(parts) < 2:
        await event.reply("Usage: /preview <voice_number>")
        return

    voice = parts[1]
    if voice not in tts_manager.get_current_voices():
        await event.reply(f"Voice '{voice}' not available. Use /voices to see available voices.")
        return

    await event.reply(f"🔊 Generating preview for voice {voice}...")

    sample_text = "Hello, this is a preview of how this voice sounds."
    audio_data = await tts_manager.generate_audio(sample_text, voice)

    if audio_data:
        audio_file = io.BytesIO(audio_data)
        audio_file.name = f"preview_voice_{voice}.mp3"
        await client.send_file(event.chat_id, audio_file)
    else:
        await event.reply("❌ Failed to generate preview.")

@client.on(events.NewMessage(pattern='/help'))
async def help_handler(event):
    """Show comprehensive help"""
    help_message = (
        "🤖 **Enhanced TTS Bot Help**\n\n"
        "**Basic Commands:**\n"
        "/start - Show welcome message\n"
        "/help - Show this help\n\n"
        "**TTS Commands:**\n"
        "/provider - Switch TTS provider\n"
        "/voices - Show available voices\n"
        "/speed - Set speech speed (0.5-2.0)\n"
        "/preview <voice> - Preview a voice\n\n"
        "**Usage:**\n"
        "1. Send any text to convert to speech\n"
        "2. Select a voice from the buttons\n"
        "3. Receive your audio file\n\n"
        "**Providers:**\n" +
        "\n".join(f"• {provider.capitalize()}" for provider in tts_manager.get_available_providers()) +
        f"\n\n**Current Provider:** {tts_manager.get_provider().name}\n\n"
        "**Limits:**\n"
        f"• Text length: {TEXT_BYTE_LIMIT} bytes max\n"
        f"• Speed range: 0.5-2.0\n"
        "• Audio format: MP3\n\n"
        "*Made with ❤️ by Harshit Shrivastav*"
    )

    await event.reply(help_message)

@client.on(events.NewMessage(func=lambda e: e.is_private and not e.text.startswith('/')))
async def text_input_handler(event):
    """Enhanced text input handler"""
    user_id = event.sender_id
    text = event.text.strip()

    if not text:
        await event.reply("Please send some text to convert to speech.")
        return

    if len(text.encode('utf-8')) > TEXT_BYTE_LIMIT:
        await event.reply(f"Text must not be over {TEXT_BYTE_LIMIT} UTF-8 characters.")
        return

    # Store user session
    if user_id not in user_sessions:
        user_sessions[user_id] = {}
    user_sessions[user_id]['text'] = text

    # Create voice selection buttons
    voices_list = tts_manager.get_current_voices_list()
    if not voices_list:
        await event.reply("No voices available for current provider.")
        return

    voice_buttons = []
    current_provider = tts_manager.get_provider().name

    # Show first 20 voices for usability
    for i in range(0, min(len(voices_list), 20), 2):
        chunk = voices_list[i:i + 2]
        row = [Button.inline(voice_label, data=str(index + 1).encode())
               for index, voice_label in enumerate(chunk, start=i + 1)]
        voice_buttons.append(row)

    message = (f"**Your Input:** \"{text[:100]}{'...' if len(text) > 100 else ''}\"\n\n"
              f"**Provider:** {current_provider}\n"
              f"**Speed:** {user_sessions[user_id].get('speed', 1.0)}\n\n"
              "Select a voice:")

    await event.reply(message, buttons=voice_buttons)

@client.on(events.CallbackQuery())
async def callback_handler(event):
    """Handle all callback queries"""
    user_id = event.sender_id
    data = event.data.decode()

    if data == "switch_provider":
        await provider_handler(event)
        await event.answer()
    elif data == "show_voices":
        await voices_handler(event)
        await event.answer()
    elif data.startswith("provider_"):
        provider = data.replace("provider_", "")
        if tts_manager.set_provider(provider):
            await event.answer(f"Switched to {provider} provider")
            # Update main menu
            await start_handler(event)
        else:
            await event.answer("Failed to switch provider")
    else:
        # Voice selection
        await voice_selection_handler(event)

async def voice_selection_handler(event):
    """Enhanced voice selection handler"""
    user_id = event.sender_id
    selected_voice = event.data.decode()

    await event.answer(f"You selected: Voice {selected_voice}")

    if user_id not in user_sessions or 'text' not in user_sessions[user_id]:
        await event.reply("No text entered. Please send text first.")
        return

    text = user_sessions[user_id]['text']
    speed = user_sessions[user_id].get('speed', 1.0)

    # Generate audio
    audio_data = await tts_manager.generate_audio(text, selected_voice, speed=speed)

    if audio_data:
        audio_file = io.BytesIO(audio_data)
        audio_file.name = f"tts_audio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"

        caption = (
            f"✅ **Audio Generated!**\n\n"
            f"**Text:** {text[:100]}{'...' if len(text) > 100 else ''}\n"
            f"**Voice:** {selected_voice}\n"
            f"**Provider:** {tts_manager.get_provider().name}\n"
            f"**Speed:** {speed}"
        )

        await client.send_file(event.chat_id, audio_file, caption=caption)

        # Clean up session
        del user_sessions[user_id]['text']
    else:
        await event.reply("❌ Failed to generate audio. Please try again.")

async def speed_input_handler(event):
    """Handle speed input from user"""
    user_id = event.sender_id
    text = event.text.strip()

    try:
        speed = float(text)
        if 0.5 <= speed <= 2.0:
            if user_id not in user_sessions:
                user_sessions[user_id] = {}
            user_sessions[user_id]['speed'] = speed
            await event.reply(f"✅ Speed set to {speed}")
        else:
            await event.reply("❌ Speed must be between 0.5 and 2.0")
    except ValueError:
        await event.reply("❌ Please send a valid number between 0.5 and 2.0")

# Register speed handler
@client.on(events.NewMessage(func=lambda e: e.is_private and e.sender_id in user_sessions and
                            user_sessions[e.sender_id].get('awaiting_speed')))
async def handle_speed_input(event):
    await speed_input_handler(event)

def main():
    """Enhanced main function"""
    logger.info("Starting Enhanced TTS Bot...")
    logger.info(f"Available providers: {tts_manager.get_available_providers()}")
    logger.info(f"Current provider: {tts_manager.get_provider().name}")

    # Start API server if enabled (in background)
    if config.get('server.enabled', False):
        logger.info("Starting API server in background...")
        asyncio.create_task asyncio.to_thread(lambda: __import__('api_server').main())

    if not tts_manager.get_provider().name == 'TikTokTTSProvider':
        # Check TikTok service availability if it's the default provider
        from enhanced_functions import check_service_availability
        if hasattr(tts_manager.get_provider(), 'ENDPOINT') and not check_service_availability():
            logger.warning("TikTok TTS service is unavailable")

    logger.info("Bot is running...")
    logger.info("Enhanced Multi-Provider TTS Bot by Harshit Shrivastav")

    try:
        client.run_until_disconnected()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Error running Telegram bot: {e}")

if __name__ == "__main__":
    main()