import io
import os
import logging
from os import environ
from telethon import TelegramClient, events, Button
from telethon.errors import FloodWait, MessageNotModified
from functions import *
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Validate configuration
try:
    Config.validate()
except ValueError as e:
    logger.error(f"Configuration error: {e}")
    exit(1)

# Initialize Telegram client
client = TelegramClient('tiktok_tts_bot', Config.API_ID, Config.API_HASH).start(bot_token=Config.BOT_TOKEN)

# User state storage
user_text = {}
user_state = {}

@client.on(events.NewMessage(pattern='/start'))
async def start_handler(event):
    """Handle /start command"""
    try:
        welcome_message = """
🎙️ **Welcome to TikTok TTS Bot!**

I can convert your text to speech using TikTok's TTS service.

**Features:**
• 45+ different voices
• Multiple languages supported
• Character voices and singing voices
• Fast and high-quality audio

**Commands:**
/start - Show this message
/voices - List all available voices
/help - Show help information
/status - Check service status

Simply send me any text, and I'll convert it to speech!
        """
        
        await event.reply(welcome_message, buttons=[
            Button.url("Source Code", url="https://github.com/Harshit-shrivastav/TikTok-TTS-Bot"),
            Button.inline("View Voices", data="view_voices")
        ])
        
        logger.info(f"Started conversation with user {event.sender_id}")
        
    except Exception as e:
        logger.error(f"Error in start_handler: {e}")
        await event.reply("❌ An error occurred. Please try again.")

@client.on(events.NewMessage(pattern='/help'))
async def help_handler(event):
    """Handle /help command"""
    try:
        help_message = """
📖 **Help & Usage Guide**

**Basic Usage:**
1. Send any text message
2. Select a voice from the inline keyboard
3. Receive your audio file

**Available Commands:**
• /start - Welcome message
• /voices - Browse all voices
• /help - Show this help
• /status - Check service status

**Voice Categories:**
• English (US, UK, Australia)
• Spanish (Spain, Mexico)
• French, German, Italian
• Portuguese, Indonesian
• Japanese, Korean
• Character voices
• Singing voices

**Tips:**
• Text must be under 300 bytes
• Longer texts will be split automatically
• Some voices work better for certain languages

Need help? Contact the administrator!
        """
        
        await event.reply(help_message)
        
    except Exception as e:
        logger.error(f"Error in help_handler: {e}")
        await event.reply("❌ An error occurred. Please try again.")

@client.on(events.NewMessage(pattern='/voices'))
async def voices_handler(event):
    """Handle /voices command"""
    try:
        await show_voice_categories(event)
        
    except Exception as e:
        logger.error(f"Error in voices_handler: {e}")
        await event.reply("❌ An error occurred. Please try again.")

@client.on(events.NewMessage(pattern='/status'))
async def status_handler(event):
    """Handle /status command"""
    try:
        is_available = check_service_availability()
        
        status_text = f"🔍 **Service Status:**\n\n"
        status_text += f"• TikTok TTS: {'✅ Online' if is_available else '❌ Offline'}\n"
        status_text += f"• Total Voices: {len(voices_list)}\n"
        status_text += f"• Bot Version: 1.0.0\n"
        
        if is_available:
            status_text += "\n✅ All systems operational!"
        else:
            status_text += "\n⚠️ Service may be temporarily unavailable."
        
        await event.reply(status_text)
        
    except Exception as e:
        logger.error(f"Error in status_handler: {e}")
        await event.reply("❌ An error occurred while checking status.")

async def show_voice_categories(event):
    """Show voice categories to user"""
    try:
        categories = [
            ("English Voices", [str(i) for i in range(1, 10)]),
            ("European Voices", [str(i) for i in range(10, 15)]),
            ("Asian Voices", [str(i) for i in range(24, 32)]),
            ("Character Voices", [str(i) for i in range(32, 38)]),
            ("Singing Voices", [str(i) for i in range(37, 46)])
        ]
        
        keyboard = []
        for category_name, voice_ids in categories:
            keyboard.append([Button.inline(category_name, data=f"category_{category_name.lower().replace(' ', '_')}")])
        
        await event.reply("🎭 **Choose a voice category:**", buttons=keyboard)
        
    except Exception as e:
        logger.error(f"Error showing voice categories: {e}")
        raise

@client.on(events.NewMessage(func=lambda e: e.is_private and not e.text.startswith('/'), pattern=r'(?!^/).*'))
async def text_input_handler(event):
    """Handle text input for TTS conversion"""
    try:
        user_id = event.sender_id
        text = event.text.strip()
        
        if not text:
            await event.reply("❌ Please send some text to convert to speech.")
            return
        
        # Validate text length
        if not validate_text_length(text):
            chunks = split_text_if_needed(text)
            if len(chunks) > 1:
                await event.reply(
                    f"📝 **Text will be split into {len(chunks)} parts** due to length limits.\n"
                    "Please select a voice for conversion:"
                )
            else:
                await event.reply("❌ Text is too long. Please send shorter text.")
                return
        else:
            await event.reply("🎙️ **Select a voice for conversion:**")
        
        # Store user text
        user_text[user_id] = text
        
        # Create voice selection keyboard
        await show_voice_selection(event)
        
    except Exception as e:
        logger.error(f"Error in text_input_handler: {e}")
        await event.reply("❌ An error occurred. Please try again.")

async def show_voice_selection(event):
    """Show voice selection keyboard"""
    try:
        voice_buttons = []
        
        # Show voices in rows of 2
        for i in range(0, len(voices_list), 2):
            chunk = voices_list[i:i + 2]
            row = []
            for index, voice_label in enumerate(chunk, start=i + 1):
                row.append(Button.inline(voice_label, data=str(index)))
            voice_buttons.append(row)
        
        # Add navigation buttons
        voice_buttons.append([
            Button.inline("🔍 Search by Language", data="search_language"),
            Button.inline("📋 View All", data="view_all")
        ])
        
        await event.reply("Choose a voice:", buttons=voice_buttons)
        
    except Exception as e:
        logger.error(f"Error showing voice selection: {e}")
        raise

@client.on(events.CallbackQuery())
async def voice_selection_handler(event):
    """Handle voice selection and other callback queries"""
    try:
        user_id = event.sender_id
        data = event.data.decode()
        
        # Handle different callback types
        if data == "view_voices":
            await show_voice_categories(event)
            await event.answer()
            
        elif data.startswith("category_"):
            category = data.replace("category_", "")
            await show_category_voices(event, category)
            await event.answer()
            
        elif data == "search_language":
            await event.edit("🔍 **Enter a language to search for voices:**\n(e.g., 'english', 'spanish', 'japanese')")
            user_state[user_id] = "searching_language"
            await event.answer()
            
        elif data == "view_all":
            await show_all_voices(event)
            await event.answer()
            
        elif data.isdigit():
            # Voice selection
            await process_voice_selection(event, data)
            
        else:
            await event.answer("Unknown action")
            
    except FloodWait as e:
        logger.warning(f"Flood wait: {e.seconds} seconds")
        await event.answer(f"Please wait {e.seconds} seconds...")
        
    except MessageNotModified:
        # This can happen if user clicks the same button twice
        pass
        
    except Exception as e:
        logger.error(f"Error in voice_selection_handler: {e}")
        try:
            await event.answer("❌ An error occurred")
        except:
            pass

async def show_category_voices(event, category):
    """Show voices for a specific category"""
    try:
        category_map = {
            "english_voices": list(range(1, 10)),
            "european_voices": list(range(10, 15)),
            "asian_voices": list(range(24, 32)),
            "character_voices": list(range(32, 38)),
            "singing_voices": list(range(37, 46))
        }
        
        voice_indices = category_map.get(category, [])
        keyboard = []
        
        for i in voice_indices:
            voice_name = voices_list[i-1]
            keyboard.append([Button.inline(voice_name, data=str(i))])
        
        keyboard.append([Button.inline("« Back", data="view_voices")])
        
        await event.edit(f"🎭 **{category.replace('_', ' ').title()}:**", buttons=keyboard)
        
    except Exception as e:
        logger.error(f"Error showing category voices: {e}")
        raise

async def show_all_voices(event):
    """Show all voices with pagination"""
    try:
        keyboard = []
        
        # Show first 20 voices
        for i in range(1, 21):
            voice_name = voices_list[i-1]
            keyboard.append([Button.inline(f"{i}. {voice_name}", data=str(i))])
        
        keyboard.append([
            Button.inline("« Back", data="view_voices"),
            Button.inline("More »", data="more_voices")
        ])
        
        await event.edit("🎭 **All Voices (Page 1):**", buttons=keyboard)
        
    except Exception as e:
        logger.error(f"Error showing all voices: {e}")
        raise

async def process_voice_selection(event, voice_id):
    """Process voice selection and generate audio"""
    try:
        user_id = event.sender_id
        
        # Get user text
        text = user_text.get(user_id)
        if not text:
            await event.answer("No text found! Please send text first.")
            return
        
        # Show processing message
        processing_msg = await event.reply("🔄 **Processing your request...**")
        
        # Get voice info
        voice_info = get_voice_info(voice_id)
        if not voice_info:
            await event.answer("Invalid voice selected!")
            return
        
        # Split text if needed
        chunks = split_text_if_needed(text)
        
        try:
            if len(chunks) == 1:
                # Single chunk processing
                await processing_msg.edit("🔄 **Generating audio...**")
                
                audio_data = generate_audio(text, voice_id)
                
                if audio_data:
                    audio_file = io.BytesIO(audio_data)
                    audio_file.name = f"audio.{Config.AUDIO_FORMAT}"
                    
                    await client.send_file(
                        event.chat_id,
                        audio_file,
                        caption=f"🎵 **Here's your audio!**\nVoice: {voice_info['name']}"
                    )
                    
                    await processing_msg.delete()
                    await event.answer(f"Generated with {voice_info['name']}")
                else:
                    await processing_msg.edit("❌ **Failed to generate audio.**\nThe service may be temporarily unavailable.")
                    await event.answer("Generation failed")
                    
            else:
                # Multiple chunks processing
                await processing_msg.edit(f"🔄 **Processing {len(chunks)} parts...**")
                
                for i, chunk in enumerate(chunks):
                    await processing_msg.edit(f"🔄 **Processing part {i+1}/{len(chunks)}...**")
                    
                    audio_data = generate_audio(chunk, voice_id)
                    
                    if audio_data:
                        audio_file = io.BytesIO(audio_data)
                        audio_file.name = f"audio_part_{i+1}.{Config.AUDIO_FORMAT}"
                        
                        await client.send_file(
                            event.chat_id,
                            audio_file,
                            caption=f"🎵 **Part {i+1}/{len(chunks)}**\nVoice: {voice_info['name']}"
                        )
                    else:
                        await processing_msg.edit(f"❌ **Failed to generate part {i+1}**")
                        return
                
                await processing_msg.delete()
                await event.answer(f"Generated {len(chunks)} parts with {voice_info['name']}")
                
        except Exception as e:
            logger.error(f"Error during audio generation: {e}")
            await processing_msg.edit("❌ **An error occurred while generating audio.**\nPlease try again later.")
            await event.answer("Error occurred")
            
    except Exception as e:
        logger.error(f"Error in process_voice_selection: {e}")
        try:
            await event.answer("❌ An error occurred")
        except:
            pass

def main():
    """Main function to run the bot"""
    try:
        logger.info("Starting TikTok TTS Bot...")
        
        # Check service availability
        if not check_service_availability():
            logger.warning("TikTok TTS service is not available. Bot may not function properly.")
        
        logger.info("Bot is running...")
        logger.info("Hit ⭐ to github repo, if you liked my work.")
        logger.info("Written by Harshit-shrivastav.")
        
        client.run_until_disconnected()
        
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error running bot: {e}")
        raise

if __name__ == "__main__":
    main()
