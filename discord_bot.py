import os
import discord
from discord.ext import commands
import asyncio
import logging
from io import BytesIO
from functions import (
    generate_audio, split_text, check_service_availability,
    get_voice_info, get_available_providers, get_voices_by_provider,
    voices_list, voices_map, provider_map
)
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Discord Bot Configuration
DISCORD_TOKEN = os.environ.get('DISCORD_TOKEN')
DISCORD_PREFIX = '!'

# Bot Configuration
TEXT_BYTE_LIMIT = 300
AUDIO_FORMAT = 'mp3'
MAX_TEXT_LENGTH = 3000

# Initialize Discord bot
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=DISCORD_PREFIX, intents=intents)

# User state storage
user_text = {}
user_settings = {}

@bot.event
async def on_ready():
    """Called when the bot is ready"""
    logger.info(f'Logged in as {bot.user.name}')
    logger.info(f'Bot ID: {bot.user.id}')
    
    # Check service availability
    services = check_service_availability()
    logger.info(f"Service availability: {services}")

@bot.command(name='tts')
async def tts(ctx, *, text: str = None):
    """Convert text to speech"""
    if not text:
        await ctx.send("❌ Please provide text to convert. Usage: `!tts your text here`")
        return
    
    if len(text) > MAX_TEXT_LENGTH:
        await ctx.send(f"❌ Text is too long. Maximum length is {MAX_TEXT_LENGTH} characters.")
        return
    
    # Store user text
    user_text[ctx.author.id] = text
    
    # Create voice selection embed
    embed = discord.Embed(
        title="🎙️ Select a Voice",
        description="Choose a voice number from the list below:",
        color=discord.Color.blue()
    )
    
    # Show first 10 voices
    for i in range(min(10, len(voices_list))):
        embed.add_field(
            name=f"#{i+1}",
            value=voices_list[i],
            inline=False
        )
    
    embed.set_footer(text="Type the voice number (e.g., '1') or use !voices for more options")
    
    await ctx.send(embed=embed)

@bot.command(name='voices')
async def voices(ctx, provider: str = None):
    """List available voices"""
    if provider:
        provider = provider.lower()
        if provider in get_available_providers():
            voice_ids = get_voices_by_provider(provider)
            embed = discord.Embed(
                title=f"🎭 {provider.title()} Voices",
                color=discord.Color.green()
            )
            
            for voice_id in voice_ids[:20]:  # Show first 20
                voice_info = get_voice_info(voice_id)
                embed.add_field(
                    name=f"#{voice_id}",
                    value=voice_info['name'],
                    inline=False
                )
            
            await ctx.send(embed=embed)
        else:
            await ctx.send(f"❌ Unknown provider: {provider}")
    else:
        providers = get_available_providers()
        embed = discord.Embed(
            title="🎭 Available Providers",
            description="Choose a provider to see its voices:",
            color=discord.Color.blue()
        )
        
        for provider in providers:
            embed.add_field(
                name=provider.title(),
                value=f"Use `!voices {provider}` to see voices",
                inline=False
            )
        
        await ctx.send(embed=embed)

@bot.command(name='providers')
async def providers(ctx):
    """Show available TTS providers"""
    services = check_service_availability()
    
    embed = discord.Embed(
        title="🔍 Service Status",
        color=discord.Color.gold()
    )
    
    for provider, available in services.items():
        status = "✅ Online" if available else "❌ Offline"
        embed.add_field(
            name=provider.title(),
            value=status,
            inline=False
        )
    
    await ctx.send(embed=embed)

@bot.command(name='settings')
async def settings(ctx):
    """Show current settings"""
    user_id = ctx.author.id
    current_settings = user_settings.get(user_id, {})
    
    embed = discord.Embed(
        title="⚙️ Your Settings",
        color=discord.Color.purple()
    )
    
    embed.add_field(
        name="Provider",
        value=current_settings.get('provider', 'TikTok (Default)'),
        inline=False
    )
    
    embed.add_field(
        name="Speed",
        value=f"{current_settings.get('speed', '1.0x')}",
        inline=False
    )
    
    embed.add_field(
        name="Pitch",
        value=current_settings.get('pitch', 'Default'),
        inline=False
    )
    
    embed.set_footer(text="Use !set_provider, !set_speed, !set_pitch to change settings")
    
    await ctx.send(embed=embed)

@bot.command(name='set_provider')
async def set_provider(ctx, provider: str):
    """Set default TTS provider"""
    user_id = ctx.author.id
    provider = provider.lower()
    
    if provider in get_available_providers():
        if user_id not in user_settings:
            user_settings[user_id] = {}
        user_settings[user_id]['provider'] = provider
        
        await ctx.send(f"✅ Default provider set to **{provider.title()}**")
    else:
        await ctx.send(f"❌ Unknown provider: {provider}")

@bot.command(name='set_speed')
async def set_speed(ctx, speed: float):
    """Set speech speed"""
    user_id = ctx.author.id
    
    if 0.5 <= speed <= 2.0:
        if user_id not in user_settings:
            user_settings[user_id] = {}
        user_settings[user_id]['speed'] = speed
        await ctx.send(f"✅ Speech speed set to **{speed}x**")
    else:
        await ctx.send("❌ Speed must be between 0.5 and 2.0")

@bot.command(name='set_pitch')
async def set_pitch(ctx, pitch: int):
    """Set pitch"""
    user_id = ctx.author.id
    
    if -20 <= pitch <= 20:
        if user_id not in user_settings:
            user_settings[user_id] = {}
        user_settings[user_id]['pitch'] = pitch
        await ctx.send(f"✅ Pitch set to **{pitch}**")
    else:
        await ctx.send("❌ Pitch must be between -20 and 20")

@bot.command(name='reset_settings')
async def reset_settings(ctx):
    """Reset settings to defaults"""
    user_id = ctx.author.id
    if user_id in user_settings:
        del user_settings[user_id]
    await ctx.send("✅ Settings reset to defaults")

@bot.command(name='help')
async def help(ctx):
    """Show help message"""
    embed = discord.Embed(
        title="🤖 Enhanced TTS Bot Help",
        description="Multi-provider Text-to-Speech bot for Discord",
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name="Basic Commands",
        value="`!tts <text>` - Convert text to speech\n"
              "`!voices [provider]` - List available voices\n"
              "`!providers` - Show service status",
        inline=False
    )
    
    embed.add_field(
        name="Settings Commands",
        value="`!settings` - Show current settings\n"
              "`!set_provider <provider>` - Set default provider\n"
              "`!set_speed <0.5-2.0>` - Set speech speed\n"
              "`!set_pitch <-20 to 20>` - Set pitch\n"
              "`!reset_settings` - Reset to defaults",
        inline=False
    )
    
    embed.add_field(
        name="Examples",
        value="`!tts Hello world!`\n"
              "`!tts This is a longer text that will be converted to speech`\n"
              "`!set_provider google`\n"
              "`!set_speed 1.5`",
        inline=False
    )
    
    embed.set_footer(text="Made with ❤️ by Harshit Shrivastav")
    
    await ctx.send(embed=embed)

@bot.event
async def on_message(message):
    """Handle voice number selection"""
    if message.author == bot.user:
        return
    
    # Check if message is a voice number
    if message.content.isdigit() and message.author.id in user_text:
        voice_id = message.content
        text = user_text[message.author.id]
        
        # Validate voice ID
        if voice_id not in voices_map:
            await message.channel.send("❌ Invalid voice number. Please try again.")
            return
        
        # Process TTS request
        await process_tts_request(message, text, voice_id)
    
    # Process commands
    await bot.process_commands(message)

async def process_tts_request(message, text, voice_id):
    """Process TTS request and send audio"""
    # Show processing message
    processing_msg = await message.channel.send("🔄 **Processing your request...**")
    
    try:
        # Get user settings
        user_prefs = user_settings.get(message.author.id, {})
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
            await processing_msg.edit(content=f"🔄 **Processing part {i+1}/{len(chunks)}...**")
            
            audio_data = generate_audio(chunk, voice_id, provider, **gen_params)
            
            if audio_data:
                audio_files.append(audio_data)
            else:
                await processing_msg.edit(content=f"❌ **Failed to generate audio for part {i+1}**")
                return
        
        # Send audio file(s)
        if len(audio_files) == 1:
            # Single audio file
            audio_file = discord.File(
                BytesIO(audio_files[0]),
                filename=f"tts_output.{AUDIO_FORMAT}"
            )
            
            embed = discord.Embed(
                title="🎵 Your Audio is Ready!",
                description=f"Voice: {voices_list[int(voice_id)-1]}\nProvider: {provider.title()}",
                color=discord.Color.green()
            )
            
            await message.channel.send(embed=embed, file=audio_file)
        else:
            # Multiple audio files
            await processing_msg.edit(content=f"📦 **Sending {len(audio_files)} audio files...**")
            
            for i, audio_data in enumerate(audio_files):
                audio_file = discord.File(
                    BytesIO(audio_data),
                    filename=f"tts_part_{i+1}.{AUDIO_FORMAT}"
                )
                
                embed = discord.Embed(
                    title=f"🎵 Part {i+1}/{len(audio_files)}",
                    description=f"Voice: {voices_list[int(voice_id)-1]}",
                    color=discord.Color.green()
                )
                
                await message.channel.send(embed=embed, file=audio_file)
        
        await processing_msg.delete()
        
        # Clean up user text
        if message.author.id in user_text:
            del user_text[message.author.id]
        
    except Exception as e:
        logger.error(f"Error generating audio: {e}")
        await processing_msg.edit(content="❌ **An error occurred while generating audio.**\nPlease try again later.")

def main():
    """Main function to run the Discord bot"""
    if not DISCORD_TOKEN:
        logger.error("DISCORD_TOKEN not found in environment variables")
        return
    
    logger.info("Starting Enhanced TTS Discord Bot...")
    bot.run(DISCORD_TOKEN)

if __name__ == '__main__':
    main()
