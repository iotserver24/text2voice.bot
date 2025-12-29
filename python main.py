import io
import os
from os import environ
from telethon import TelegramClient, events, Button
from dotenv import load_dotenv
from functions import (
    generate_audio, check_service_availability, all_voices_list, all_voices_map,
    get_voice_provider, preview_voice
)

load_dotenv()

API_ID = environ.get('API_ID')
API_HASH = environ.get('API_HASH')
BOT_TOKEN = environ.get('BOT_TOKEN')

TEXT_BYTE_LIMIT = 300
AUDIO_FORMAT = 'mp3'

client = TelegramClient('tiktok_tts_bot', API_ID, API_HASH).start(bot_token=BOT_TOKEN)

user_text = {}
user_settings = {}  # Store speed, pitch, format preferences

@client.on(events.NewMessage(pattern='/start'))
async def start_handler(event):
    """Handle /start command"""
    welcome_message = (
        "🎙️ **Welcome to the Multi-Provider TTS Bot!**\n\n"
        "I can convert text to speech using multiple providers:\n"
        "• 🎵 TikTok TTS\n"
        "• 🌐 Google Cloud TTS\n"
        "• 🔊 Azure Speech\n\n"
        "Simply send me any text, and I'll help you convert it to speech!\n\n"
        "Commands:\n"
        "• /settings - Configure voice settings\n"
        "• /preview - Preview a voice\n"
        "• /providers - Check available providers\n"
        "• /help - Show this help message"
    )
    
    await event.reply(welcome_message, buttons=[
        [Button.url("Source Code", url="https://github.com/Harshit-shrivastav/TikTok-TTS-Bot")]
    ])

@client.on(events.NewMessage(pattern='/help'))
async def help_handler(event):
    """Handle /help command"""
    help_message = (
        "🤖 **Bot Commands:**\n\n"
        "• /start - Start the bot\n"
        "• /help - Show this help\n"
        "• /settings - Configure voice settings (speed, pitch, format)\n"
        "• /preview - Preview a voice before using it\n"
        "• /providers - Check which TTS providers are available\n\n"
        "**How to use:**\n"
        "1. Send any text message\n"
        "2. Select a voice from the inline keyboard\n"
        "3. Receive your audio file!\n\n"
        "💡 **Tip:** Use /settings to customize speech speed, pitch, and audio format!"
    )
    
    await event.reply(help_message)

@client.on(events.NewMessage(pattern='/providers'))
async def providers_handler(event):
    """Handle /providers command"""
    services = check_service_availability()
    
    status_text = "🔍 **TTS Provider Status:**\n\n"
    
    if services.get('tiktok'):
        status_text += "✅ TikTok TTS - Available\n"
    else:
        status_text += "❌ TikTok TTS - Unavailable\n"
    
    if services.get('google'):
        status_text += "✅ Google Cloud TTS - Available\n"
    else:
        status_text += "❌ Google Cloud TTS - Not configured\n"
    
    if services.get('azure'):
        status_text += "✅ Azure Speech - Available\n"
    else:
        status_text += "❌ Azure Speech - Not configured\n"
    
    await event.reply(status_text)

@client.on(events.NewMessage(pattern='/settings'))
async def settings_handler(event):
    """Handle /settings command"""
    user_id = event.sender_id
    
    # Get current settings or defaults
    settings = user_settings.get(user_id, {
        'speed': 1.0,
        'pitch': 0.0,
        'format': 'mp3'
    })
    
    keyboard = [
        [
            Button.inline(f"⚡ Speed: {settings['speed']}x", data=f"setting_speed_{user_id}"),
            Button.inline(f"🎵 Pitch: {settings['pitch']}", data=f"setting_pitch_{user_id}")
        ],
        [
            Button.inline(f"📁 Format: {settings['format'].upper()}", data=f"setting_format_{user_id}"),
            Button.inline("🔙 Back to Menu", data=f"setting_back_{user_id}")
        ]
    ]
    
    message = (
        "⚙️ **Voice Settings:**\n\n"
        f"• Speed: {settings['speed']}x\n"
        f"• Pitch: {settings['pitch']}\n"
        f"• Format: {settings['format'].upper()}\n\n"
        "Select an option to change:"
    )
    
    await event.reply(message, buttons=keyboard)

@client.on(events.NewMessage(pattern='/preview'))
async def preview_handler(event):
    """Handle /preview command"""
    keyboard = []
    
    # Group voices by provider
    current_row = []
    for i, voice in enumerate(all_voices_list):
        voice_key = str(i + 1)
        current_row.append(Button.inline(voice, data=f"preview_{voice_key}"))
        
        if len(current_row) == 2:  # 2 buttons per row
            keyboard.append(current_row)
            current_row = []
    
    if current_row:  # Add remaining buttons
        keyboard.append(current_row)
    
    await event.reply(
        "🎤 **Select a voice to preview:**\n\n"
        "Choose a voice to hear a short preview:",
        buttons=keyboard
    )

@client.on(events.NewMessage(func=lambda e: e.is_private and not e.text.startswith('/'), pattern=r'(?!^/).*'))
async def text_input_handler(event):
    """Handle text input for TTS conversion"""
    user_id = event.sender_id
    text = event.text
    
    # Check text length
    if len(text.encode('utf-8')) > TEXT_BYTE_LIMIT:
        await event.reply(
            f"⚠️ Text too long! Please keep it under {TEXT_BYTE_LIMIT} bytes."
        )
        return
    
    # Store user text
    user_text[user_id] = text
    
    # Create voice selection keyboard
    keyboard = []
    
    # Group voices by provider
    current_row = []
    for i, voice in enumerate(all_voices_list):
        voice_key = str(i + 1)
        current_row.append(Button.inline(voice, data=f"voice_{voice_key}"))
        
        if len(current_row) == 2:  # 2 buttons per row
            keyboard.append(current_row)
            current_row = []
    
    if current_row:  # Add remaining buttons
        keyboard.append(current_row)
    
    await event.reply(
        f'Your Input: "{text}"\n\n🎙️ **Select a voice:**\n\n'
        "Choose from our available voices:",
        buttons=keyboard
    )

@client.on(events.CallbackQuery())
async def callback_handler(event):
    """Handle callback queries from inline keyboards"""
    data = event.data.decode('utf-8')
    user_id = event.sender_id
    
    # Handle voice selection
    if data.startswith('voice_'):
        voice_key = data.replace('voice_', '')
        
        if voice_key in all_voices_map:
            voice_id = all_voices_map[voice_key]
            provider = get_voice_provider(voice_key)
            
            # Get user settings
            settings = user_settings.get(user_id, {
                'speed': 1.0,
                'pitch': 0.0,
                'format': 'mp3'
            })
            
            # Get stored text
            text = user_text.get(user_id)
            if not text:
                await event.answer("❌ No text found. Please send text first.", alert=True)
                return
            
            # Generate audio
            await event.answer("🎵 Generating audio...", alert=False)
            
            audio_data = generate_audio(
                text=text,
                voice=voice_id,
                provider=provider,
                speed=settings['speed'],
                pitch=settings['pitch'],
                format=settings['format']
            )
            
            if audio_data:
                # Send audio file
                audio_file = io.BytesIO(audio_data)
                audio_file.name = f"tts.{settings['format']}"
                
                await client.send_file(
                    event.chat_id,
                    audio_file,
                    caption=f"🎵 Generated using {provider.title()} TTS"
                )
            else:
                await event.answer("❌ Failed to generate audio. Please try again.", alert=True)
    
    # Handle voice preview
    elif data.startswith('preview_'):
        voice_key = data.replace('preview_', '')
        
        if voice_key in all_voices_map:
            provider = get_voice_provider(voice_key)
            
            await event.answer("🎤 Generating preview...", alert=False)
            
            audio_data = preview_voice(voice_key, provider)
            
            if audio_data:
                # Send preview audio
                audio_file = io.BytesIO(audio_data)
                audio_file.name = "preview.mp3"
                
                await client.send_file(
                    event.chat_id,
                    audio_file,
                    caption=f"🎤 Voice preview ({provider.title()})"
                )
            else:
                await event.answer("❌ Failed to generate preview.", alert=True)
    
    # Handle settings callbacks
    elif data.startswith('setting_'):
        parts = data.split('_')
        setting_type = parts[1]
        
        if setting_type == 'speed':
            keyboard = [
                [
                    Button.inline("🐌 0.5x", data=f"speed_set_{user_id}_0.5"),
                    Button.inline("🚶 0.75x", data=f"speed_set_{user_id}_0.75")
                ],
                [
                    Button.inline("🏃 1.0x", data=f"speed_set_{user_id}_1.0"),
                    Button.inline("🏃‍♂️ 1.25x", data=f"speed_set_{user_id}_1.25")
                ],
                [
                    Button.inline("🚀 1.5x", data=f"speed_set_{user_id}_1.5"),
                    Button.inline("⚡ 2.0x", data=f"speed_set_{user_id}_2.0")
                ],
                [
                    Button.inline("🔙 Back", data=f"setting_back_{user_id}")
                ]
            ]
            
            await event.edit(
                "⚡ **Select speech speed:**",
                buttons=keyboard
            )
        
        elif setting_type == 'pitch':
            keyboard = [
                [
                    Button.inline("🔈 Low", data=f"pitch_set_{user_id}_-5"),
                    Button.inline("🔉 Lower", data=f"pitch_set_{user_id}_-2")
                ],
                [
                    Button.inline("🔊 Normal", data=f"pitch_set_{user_id}_0"),
                    Button.inline("📢 Higher", data=f"pitch_set_{user_id}_2")
                ],
                [
                    Button.inline("📣 High", data=f"pitch_set_{user_id}_5"),
                    Button.inline("🔙 Back", data=f"setting_back_{user_id}")
                ]
            ]
            
            await event.edit(
                "🎵 **Select voice pitch:**",
                buttons=keyboard
            )
        
        elif setting_type == 'format':
            keyboard = [
                [
                    Button.inline("🎵 MP3", data=f"format_set_{user_id}_mp3"),
                    Button.inline("🎧 OGG", data=f"format_set_{user_id}_ogg")
                ],
                [
                    Button.inline("🎼 WAV", data=f"format_set_{user_id}_wav"),
                    Button.inline("🔙 Back", data=f"setting_back_{user_id}")
                ]
            ]
            
            await event.edit(
                "📁 **Select audio format:**",
                buttons=keyboard
            )
        
        elif setting_type == 'back':
            settings = user_settings.get(user_id, {
                'speed': 1.0,
                'pitch': 0.0,
                'format': 'mp3'
            })
            
            keyboard = [
                [
                    Button.inline(f"⚡ Speed: {settings['speed']}x", data=f"setting_speed_{user_id}"),
                    Button.inline(f"🎵 Pitch: {settings['pitch']}", data=f"setting_pitch_{user_id}")
                ],
                [
                    Button.inline(f"📁 Format: {settings['format'].upper()}", data=f"setting_format_{user_id}"),
                    Button.inline("🔙 Back to Menu", data=f"setting_back_{user_id}")
                ]
            ]
            
            await event.edit(
                "⚙️ **Voice Settings:**\n\n"
                f"• Speed: {settings['speed']}x\n"
                f"• Pitch: {settings['pitch']}\n"
                f"• Format: {settings['format'].upper()}\n\n"
                "Select an option to change:",
                buttons=keyboard
            )
    
    # Handle setting values
    elif data.startswith('speed_set_'):
        parts = data.split('_')
        speed = float(parts[3])
        
        if user_id not in user_settings:
            user_settings[user_id] = {}
        
        user_settings[user_id]['speed'] = speed
        
        await event.answer(f"✅ Speed set to {speed}x", alert=True)
        
        # Go back to settings
        await settings_handler(event)
    
    elif data.startswith('pitch_set_'):
        parts = data.split('_')
        pitch = float(parts[3])
        
        if user_id not in user_settings:
            user_settings[user_id] = {}
        
        user_settings[user_id]['pitch'] = pitch
        
        await event.answer(f"✅ Pitch set to {pitch}", alert=True)
        
        # Go back to settings
        await settings_handler(event)
    
    elif data.startswith('format_set_'):
        parts = data.split('_')
        format_type = parts[3]
        
        if user_id not in user_settings:
            user_settings[user_id] = {}
        
        user_settings[user_id]['format'] = format_type
        
        await event.answer(f"✅ Format set to {format_type.upper()}", alert=True)
        
        # Go back to settings
        await settings_handler(event)

def main():
    """Main function to run the bot"""
    if not check_service_availability():
        print("⚠️ Warning: Some TTS services may not be available")
    
    print("🤖 Multi-Provider TTS Bot is running...\n")
    print("🔍 Service Status:")
    services = check_service_availability()
    for service, available in services.items():
        status = "✅" if available else "❌"
        print(f"  {status} {service.title()}: {'Available' if available else 'Unavailable'}")
    
    print("\n💬 Hit ⭐ to github repo, if you liked my work.")
    print("👤 Written by Harshit-shrivastav.")
    
    try:
        client.run_until_disconnected()
    except Exception as e:
        print(f"Error running Telegram bot: {e}")

if __name__ == "__main__":
    main()
