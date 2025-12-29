import os
from telethon import TelegramClient, events
from telethon.tl import types
from dotenv import load_dotenv
import asyncio
import logging
from io import BytesIO
from functions import (
    generate_audio, split_text, check_service_availability,
    get_voice_info, get_available_providers, get_voices_by_provider,
    voices_list, voices_map, provider_map
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Telegram Bot Configuration
API_ID = os.environ.get('API_ID')
API_HASH = os.environ.get('API_HASH')
BOT_TOKEN = os.environ.get('BOT_TOKEN')

# Bot Configuration
TEXT_BYTE_LIMIT = 300
AUDIO_FORMAT = 'mp3'
MAX_TEXT_LENGTH = 3000  # Maximum text length for chunking

# Initialize Telegram client
client = TelegramClient('tiktok_tts_bot', API_ID, API_HASH).start(bot_token=BOT_TOKEN)

# User state storage
user_text = {}
user_settings = {}  # Store user preferences like provider, speed, pitch

@client.on(events.NewMessage(pattern='/start'))
async def start_handler(event):
    """Handle /start command"""
    welcome_message = """
🎙️ **Welcome to the Enhanced TTS Bot!**

I can convert your text to speech using multiple providers:
• TikTok TTS (Free)
• Google Cloud TTS
• Azure Speech Services
• Amazon Polly

**Commands:**
/start - Show this message
/voices - List all available voices
/providers - Show available TTS providers
/settings - Configure voice settings
/status - Check service availability
/help - Show help information

Simply send me any text, and I'll convert it to speech!
    """
    
    await event.respond(welcome_message)
    logger.info(f"Started conversation with user {event.sender_id}")

@client.on(events.NewMessage(pattern='/help'))
async def help_handler(event):
    """Handle /help command"""
    help_message = """
📖 **Help & Usage Guide**

**Basic Usage:**
1. Send any text message
2. Select a voice from the inline keyboard
3. Receive your audio file

**Advanced Features:**
• **Long Text Support**: Text longer than 300 characters will be automatically split
• **Multiple Providers**: Choose from TikTok, Google, Azure, or AWS
• **Voice Settings**: Adjust speed and pitch (for supported providers)
• **Voice Preview**: Test voices before converting

**Commands:**
/voices - Browse all available voices
/providers - List TTS providers
/settings - Configure voice preferences
/status - Check which services are available
/cancel - Cancel current operation

**Tips:**
• Use /settings to set your preferred voice provider
• Some providers require API keys (check README for setup)
• Longer texts may take more time to process

Need help? Contact the bot administrator!
    """
    
    await event.respond(help_message)

@client.on(events.NewMessage(pattern='/voices'))
async def voices_handler(event):
    """Handle /voices command"""
    providers = get_available_providers()
    
    keyboard = []
    for provider in providers:
        keyboard.append([types.KeyboardButton(f"{provider.title()} Voices")])
    
    await event.respond(
        "🎭 **Select a provider to view voices:**",
        buttons=keyboard
    )

@client.on(events.NewMessage(pattern='/providers'))
async def providers_handler(event):
    """Handle /providers command"""
    services = check_service_availability()
    
    status_text = "🔍 **Service Status:**\n\n"
    for provider, available in services.items():
        status = "✅ Available" if available else "❌ Unavailable"
        status_text += f"• {provider.title()}: {status}\n"
    
    status_text += "\n💡 *Some providers may require API keys to function properly.*"
    
    await event.respond(status_text)

@client.on(events.NewMessage(pattern='/settings'))
async def settings_handler(event):
    """Handle /settings command"""
    user_id = event.sender_id
    current_settings = user_settings.get(user_id, {})
    
    settings_text = f"""
⚙️ **Your Current Settings:**

• **Provider**: {current_settings.get('provider', 'TikTok (Default)')}
• **Speed**: {current_settings.get('speed', '1.0x')}
• **Pitch**: {current_settings.get('pitch', 'Default')}
• **Audio Format**: {AUDIO_FORMAT}

**Available Settings Commands:**
/set_provider <provider> - Set default provider
/set_speed <0.5-2.0> - Set speech speed
/set_pitch <-20 to 20> - Set pitch (Google/Azure)
/reset_settings - Reset to defaults
    """
    
    keyboard = [
        [types.KeyboardButton("Set Provider")],
        [types.KeyboardButton("Set Speed")],
        [types.KeyboardButton("Set Pitch")],
        [types.KeyboardButton("Reset Settings")]
    ]
    
    await event.respond(settings_text, buttons=keyboard)

@client.on(events.NewMessage(pattern='/status'))
async def status_handler(event):
    """Handle /status command"""
    services = check_service_availability()
    
    status_text = "🔍 **Service Availability Check:**\n\n"
    
    for provider, available in services.items():
        emoji = "✅" if available else "❌"
        status_text += f"{emoji} **{provider.title()}:** "
        
        if available:
            status_text += "Online and ready"
        else:
            if provider == "tiktok":
                status_text += "Service may be down"
            else:
                status_text += "API keys not configured or service unavailable"
        
        status_text += "\n"
    
    await event.respond(status_text)

@client.on(events.NewMessage(pattern=r'/set_provider (\w+)'))
async def set_provider_handler(event):
    """Handle /set_provider command"""
    user_id = event.sender_id
    provider = event.pattern_match.group(1).lower()
    
    if provider in get_available_providers():
        if user_id not in user_settings:
            user_settings[user_id] = {}
        user_settings[user_id]['provider'] = provider
        
        await event.respond(f"✅ Default provider set to **{provider.title()}**")
    else:
        await event.respond(f"❌ Unknown provider: {provider}")

@client.on(events.NewMessage(pattern=r'/set_speed ([\d.]+)'))
async def set_speed_handler(event):
    """Handle /set_speed command"""
    user_id = event.sender_id
    try:
        speed = float(event.pattern_match.group(1))
        if 0.5 <= speed <= 2.0:
            if user_id not in user_settings:
                user_settings[user_id] = {}
            user_settings[user_id]['speed'] = speed
            await event.respond(f"✅ Speech speed set to **{speed}x**")
        else:
            await event.respond("❌ Speed must be between 0.5 and 2.0")
    except ValueError:
        await event.respond("❌ Invalid speed value")

@client.on(events.NewMessage(pattern='/reset_settings'))
async def reset_settings_handler(event):
    """Handle /reset_settings command"""
    user_id = event.sender_id
    if user_id in user_settings:
        del user_settings[user_id]
    await event.respond("✅ Settings reset to defaults")

@client.on(events.NewMessage(func=lambda e: e.is_private and not e.text.startswith('/')))
async def text_input_handler(event):
    """Handle text input for TTS conversion"""
    user_id = event.sender_id
    text = event.text.strip()
    
    if not text:
        await event.respond("❌ Please send some text to convert to speech.")
        return
    
    # Check text length
    if len(text) > MAX_TEXT_LENGTH:
        await event.respond(f"❌ Text is too long. Maximum length is {MAX_TEXT_LENGTH} characters.")
        return
    
    # Store user text
    user_text[user_id] = text
    
    # Check if text needs to be split
    chunks = split_text(text, TEXT_BYTE_LIMIT)
    
    if len(chunks) > 1:
        await event.respond(
            f"📝 **Text will be split into {len(chunks)} parts** due to length limits.\n"
            "Please select a voice for conversion:"
        )
    else:
        await event.respond("🎙️ **Select a voice for conversion:**")
    
    # Create voice selection keyboard
    keyboard = []
    user_prefs = user_settings.get(user_id, {})
    preferred_provider = user_prefs.get('provider', 'tiktok')
    
    # Show preferred provider voices first
    provider_voices = get_voices_by_provider(preferred_provider)
    for voice_id in provider_voices[:10]:  # Show first 10 voices
        voice_info = get_voice_info(voice_id)
        keyboard.append([types.KeyboardButton(voice_info['name'])])
    
    # Add "More Voices" button
    keyboard.append([types.KeyboardButton("📋 Show All Voices")])
    
    await event.respond("Choose a voice:", buttons=keyboard)

@client.on(events.CallbackQuery())
async def voice_selection_handler(event):
    """Handle voice selection"""
    user_id = event.sender_id
    data = event.data.decode()
    
    if data == "show_all":
        # Show all voices with pagination
        keyboard = []
        for i, voice_name in enumerate(voices_list[:20]):  # Show first 20
            keyboard.append([types.KeyboardButton(voice_name)])
        
        keyboard.append([types.KeyboardButton("« Back"), types.KeyboardButton("More »")])
        await event.edit("🎭 **All Voices (Page 1):**", buttons=keyboard)
        return
    
    # Find voice ID from name
    voice_id = None
    for vid, voice_name in enumerate(voices_list, 1):
        if data in voice_name:
            voice_id = str(vid)
            break
    
    if not voice_id:
        await event.answer("Voice not found!")
        return
    
    # Get text and generate audio
    text = user_text.get(user_id)
    if not text:
        await event.answer("No text found! Please send text first.")
        return
    
    # Show processing message
    processing_msg = await event.respond("🔄 **Processing your request...**")
    
    try:
        # Get user settings
        user_prefs = user_settings.get(user_id, {})
        provider = provider_map.get(voice_id, "tiktok")
        
        # Override provider if user has preference
        if 'provider' in user_prefs and provider != user_prefs['provider']:
            # Get first voice from preferred provider
            preferred_voices = get_voices_by_provider(user_prefs['provider'])
            if preferred_voices:
                voice_id = preferred_voices[0]
                provider = user_prefs['provider']
        
        # Prepare generation parameters
        gen_params = {}
        if provider in ['google', 'azure']:
            if 'speed' in user_prefs:
                gen_params['speed'] = user_prefs['speed']
            if 'pitch' in user_prefs:
                gen_params['pitch'] = user_prefs['pitch']
        
        # Split text if needed
        chunks = split_text(text, TEXT_BYTE_LIMIT)
        audio_files = []
        
        for i, chunk in enumerate(chunks):
            await processing_msg.edit(f"🔄 **Processing part {i+1}/{len(chunks)}...**")
            
            audio_data = generate_audio(chunk, voice_id, provider, **gen_params)
            
            if audio_data:
                audio_files.append(audio_data)
            else:
                await processing_msg.edit(f"❌ **Failed to generate audio for part {i+1}**")
                return
        
        # Send audio file(s)
        if len(audio_files) == 1:
            # Single audio file
            audio_file = BytesIO(audio_files[0])
            audio_file.name = f"tts_output.{AUDIO_FORMAT}"
            
            await client.send_file(
                event.chat_id,
                audio_file,
                caption=f"🎵 **Here's your audio!**\nVoice: {voices_list[int(voice_id)-1]}\nProvider: {provider.title()}"
            )
        else:
            # Multiple audio files
            await processing_msg.edit(f"📦 **Sending {len(audio_files)} audio files...**")
            
            for i, audio_data in enumerate(audio_files):
                audio_file = BytesIO(audio_data)
                audio_file.name = f"tts_part_{i+1}.{AUDIO_FORMAT}"
                
                await client.send_file(
                    event.chat_id,
                    audio_file,
                    caption=f"🎵 **Part {i+1}/{len(audio_files)}**\nVoice: {voices_list[int(voice_id)-1]}"
                )
        
        await processing_msg.delete()
        
    except Exception as e:
        logger.error(f"Error generating audio: {e}")
        await processing_msg.edit("❌ **An error occurred while generating audio.**\nPlease try again later.")

def main():
    """Main function to run the bot"""
    logger.info("Starting Enhanced TTS Bot...")
    
    # Check service availability on startup
    services = check_service_availability()
    logger.info(f"Service availability: {services}")
    
    # Run the bot
    client.run_until_disconnected()

if __name__ == '__main__':
    main()
