import os
import discord
from discord.ext import commands
import asyncio
import logging
from io import BytesIO
from functions import (
    generate_audio, split_text, check_service_availability,
    get_voice_info, get_available_providers, get_voices_by_provider
)
from config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Discord Bot Configuration
DISCORD_TOKEN = os.environ.get('DISCORD_TOKEN')
DISCORD_PREFIX = '!'

class TTSDiscordBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix=DISCORD_PREFIX, intents=intents)
        
        self.user_text = {}
        self.user_settings = {}

bot = TTSDiscordBot()

@bot.event
async def on_ready():
    """Called when the bot is ready"""
    logger.info(f'Discord bot logged in as {bot.user}')
    
    # Check service availability
    services = check_service_availability()
    logger.info(f"Service availability: {services}")

@bot.command(name='tts')
async def tts(ctx, *, text: str = None):
    """Convert text to speech"""
    if not text:
        await ctx.send("❌ Please provide text to convert to speech.")
        return
    
    if len(text) > Config.MAX_TEXT_LENGTH:
        await ctx.send(f"❌ Text is too long. Maximum length is {Config.MAX_TEXT_LENGTH} characters.")
        return
    
    # Store user text
    user_id = ctx.author.id
    bot.user_text[user_id] = text
    
    # Create voice selection embed
    embed = discord.Embed(
        title="🎙️ Select a Voice",
        description="Choose a voice provider and voice from the options below:",
        color=discord.Color.blue()
    )
    
    # Add provider options
    providers = get_available_providers()
    for provider in providers:
        voices = get_voices_by_provider(provider)
        embed.add_field(
            name=f"{provider.title()} Voices",
            value=f"Use `!{provider} <voice_number>` to select",
            inline=False
        )
    
    await ctx.send(embed=embed)

@bot.command(name='tiktok')
async def tiktok_voice(ctx, voice_number: int = None):
    """Use TikTok TTS voice"""
    await process_voice_command(ctx, 'tiktok', voice_number)

@bot.command(name='google')
async def google_voice(ctx, voice_number: int = None):
    """Use Google TTS voice"""
    await process_voice_command(ctx, 'google', voice_number)

@bot.command(name='azure')
async def azure_voice(ctx, voice_number: int = None):
    """Use Azure TTS voice"""
    await process_voice_command(ctx, 'azure', voice_number)

@bot.command(name='aws')
async def aws_voice(ctx, voice_number: int = None):
    """Use AWS Polly voice"""
    await process_voice_command(ctx, 'aws', voice_number)

async def process_voice_command(ctx, provider: str, voice_number: int = None):
    """Process voice selection and generate audio"""
    user_id = ctx.author.id
    
    if user_id not in bot.user_text:
        await ctx.send("❌ Please use `!tts <text>` first to provide text.")
        return
    
    if not voice_number:
        # Show available voices for the provider
        voices = get_voices_by_provider(provider)
        embed = discord.Embed(
            title=f"🎭 {provider.title()} Voices",
            color=discord.Color.green()
        )
        
        voice_list = []
        for voice_id in voices[:10]:  # Show first 10
            voice_info = get_voice_info(voice_id)
            voice_list.append(f"`{voice_id}`: {voice_info['name']}")
        
        embed.description = "\n".join(voice_list)
        embed.set_footer(text=f"Use !{provider} <number> to select a voice")
        
        await ctx.send(embed=embed)
        return
    
    # Generate audio
    text = bot.user_text[user_id]
    voice_id = str(voice_number)
    
    # Validate voice
    if voice_id not in get_voices_by_provider(provider):
        await ctx.send(f"❌ Invalid voice number for {provider}.")
        return
    
    # Show processing message
    processing_msg = await ctx.send("🔄 **Processing your request...**")
    
    try:
        # Split text if needed
        chunks = split_text(text, Config.TEXT_BYTE_LIMIT)
        audio_files = []
        
        for i, chunk in enumerate(chunks):
            await processing_msg.edit(content=f"🔄 **Processing part {i+1}/{len(chunks)}...**")
            
            audio_data = generate_audio(chunk, voice_id, provider)
            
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
                filename=f"tts_output.{Config.AUDIO_FORMAT}"
            )
            
            voice_info = get_voice_info(voice_id)
            await ctx.send(
                f"🎵 **Here's your audio!**\nVoice: {voice_info['name']}\nProvider: {provider.title()}",
                file=audio_file
            )
        else:
            # Multiple audio files
            await processing_msg.edit(content=f"📦 **Sending {len(audio_files)} audio files...**")
            
            for i, audio_data in enumerate(audio_files):
                audio_file = discord.File(
                    BytesIO(audio_data),
                    filename=f"tts_part_{i+1}.{Config.AUDIO_FORMAT}"
                )
                
                voice_info = get_voice_info(voice_id)
                await ctx.send(
                    f"🎵 **Part {i+1}/{len(audio_files)}**\nVoice: {voice_info['name']}",
                    file=audio_file
                )
        
        await processing_msg.delete()
        
    except Exception as e:
        logger.error(f"Error generating audio: {e}")
        await processing_msg.edit(content="❌ **An error occurred while generating audio.**")

@bot.command(name='voices')
async def list_voices(ctx):
    """List all available voices"""
    embed = discord.Embed(
        title="🎭 Available Voices",
        color=discord.Color.purple()
    )
    
    providers = get_available_providers()
    for provider in providers:
        voices = get_voices_by_provider(provider)
        embed.add_field(
            name=f"{provider.title()} ({len(voices)} voices)",
            value=f"Use `!{provider}` to see voice list",
            inline=False
        )
    
    await ctx.send(embed=embed)

@bot.command(name='status')
async def check_status(ctx):
    """Check service availability"""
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
            inline=True
        )
    
    await ctx.send(embed=embed)

@bot.command(name='help')
async def show_help(ctx):
    """Show help information"""
    embed = discord.Embed(
        title="📖 Enhanced TTS Bot Help",
        description="Multi-provider Text-to-Speech bot for Discord",
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name="Basic Commands",
        value="`!tts <text>` - Convert text to speech\n"
              "`!voices` - List all available voices\n"
              "`!status` - Check service status",
        inline=False
    )
    
    embed.add_field(
        name="Voice Selection",
        value="`!tiktok <number>` - Use TikTok voice\n"
              "`!google <number>` - Use Google voice\n"
              "`!azure <number>` - Use Azure voice\n"
              "`!aws <number>` - Use AWS voice",
        inline=False
    )
    
    embed.add_field(
        name="Usage Example",
        value="1. `!tts Hello world!`\n"
              "2. `!google 1`\n"
              "3. Receive audio file",
        inline=False
    )
    
    embed.set_footer(text="Made with ❤️ by Harshit Shrivastav")
    
    await ctx.send(embed=embed)

def run_discord_bot():
    """Run the Discord bot"""
    if not DISCORD_TOKEN:
        logger.error("DISCORD_TOKEN environment variable not set")
        return
    
    bot.run(DISCORD_TOKEN)

if __name__ == '__main__':
    run_discord_bot()
