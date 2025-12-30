import io
import os
import discord
from discord import app_commands
from discord.ext import commands
from functions import *

# Discord Bot Configuration
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
GUILD_ID = os.getenv('DISCORD_GUILD_ID')  # Optional: For specific server support

# Bot intents
intents = discord.Intents.default()
intents.message_content = True

# Initialize Discord bot
bot = commands.Bot(command_prefix='!', intents=intents)

# User session storage
user_settings = {}  # Store speed, pitch, and other settings per user

@bot.event
async def on_ready():
    """Event when bot is ready"""
    print(f'{bot.user} has connected to Discord!')
    print(f'Available in servers: {len(bot.guilds)}')

    # Sync commands
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s)")
    except Exception as e:
        print(f"Failed to sync commands: {e}")

@bot.tree.command(name="tts", description="Convert text to speech")
@app_commands.describe(
    text="The text to convert to speech",
    voice="Voice ID or provider:voice format (e.g., '1', 'google:en-US-Wavenet-D')",
    preview="Generate a preview instead of full text"
)
async def tts(interaction: discord.Interaction, text: str, voice: str = "1", preview: bool = False):
    """Convert text to speech using selected voice"""

    # Check text length
    if len(text.encode('utf-8')) > TEXT_BYTE_LIMIT:
        await interaction.response.send_message(
            f"❌ Text must not be over {TEXT_BYTE_LIMIT} UTF-8 characters.",
            ephemeral=True
        )
        return

    await interaction.response.defer()

    # Get user settings
    user_id = str(interaction.user.id)
    settings = user_settings.get(user_id, {'speed': 1.0, 'pitch': 0.0})

    # Use preview text if preview is requested
    if preview:
        text = "Hello, this is a preview of my voice."

    # Generate audio
    audio_data = generate_audio(text, voice, speed=settings['speed'], pitch=settings['pitch'])

    if audio_data:
        # Create audio file
        audio_file = discord.File(
            io.BytesIO(audio_data),
            filename=f"tts.{AUDIO_FORMAT}"
        )

        # Create embed
        embed = discord.Embed(
            title="🎙️ Text-to-Speech",
            color=discord.Color.blue()
        )

        if preview:
            embed.description = f"🎧 Voice preview for {voice}"
        else:
            # Show text preview
            text_preview = text[:200] + "..." if len(text) > 200 else text
            embed.description = f"📝 **Text**: {text_preview}"
            embed.add_field(name="🎵 Voice", value=voice, inline=True)

            if settings['speed'] != 1.0 or settings['pitch'] != 0.0:
                embed.add_field(
                    name="⚙️ Settings",
                    value=f"Speed: {settings['speed']:.1f}x | Pitch: {settings['pitch']:+.1f}st",
                    inline=True
                )

        await interaction.followup.send(embed=embed, file=audio_file)
    else:
        await interaction.followup.send(
            "❌ Failed to generate audio. The voice provider might be unavailable.",
            ephemeral=True
        )

@bot.tree.command(name="voices", description="List all available voices")
async def voices(interaction: discord.Interaction):
    """Show available voices grouped by provider"""

    embed = discord.Embed(
        title="🎵 Available Voices",
        description="Choose a voice using its ID or provider:voice format",
        color=discord.Color.green()
    )

    # TikTok Voices
    tiktok_voices = "\n".join([f"• {v}" for v in voices_list[:10]])  # Show first 10
    embed.add_field(
        name="🎭 TikTok Voices (showing first 10)",
        value=tiktok_voices + f"\n... and {len(voices_list)-10} more",
        inline=False
    )

    # Google Voices
    if os.getenv('GOOGLE_APPLICATION_CREDENTIALS'):
        google_examples = "\n".join([f"• google:{k}" for i, (k, v) in enumerate(google_voices.items()) if i < 5])
        embed.add_field(
            name="🔊 Google Cloud Voices (examples)",
            value=google_examples + f"\n... and {len(google_voices)-5} more",
            inline=False
        )

    # Azure Voices
    if os.getenv('AZURE_SPEECH_KEY'):
        azure_examples = "\n".join([f"• azure:{k}" for i, (k, v) in enumerate(azure_voices.items()) if i < 5])
        embed.add_field(
            name="💎 Azure Speech Voices (examples)",
            value=azure_examples + f"\n... and {len(azure_voices)-5} more",
            inline=False
        )

    embed.set_footer(text="Use /tts with a voice ID to generate speech")

    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="settings", description="Configure TTS settings")
@app_commands.describe(
    speed="Speech speed (0.5 - 2.0)",
    pitch="Voice pitch in semitones (-12 to +12)"
)
async def settings(interaction: discord.Interaction, speed: float = None, pitch: float = None):
    """Configure speech settings"""

    user_id = str(interaction.user.id)

    # Get current settings
    current_settings = user_settings.get(user_id, {'speed': 1.0, 'pitch': 0.0})

    # Update settings if provided
    if speed is not None:
        if 0.5 <= speed <= 2.0:
            current_settings['speed'] = speed
        else:
            await interaction.response.send_message(
                "❌ Speed must be between 0.5 and 2.0",
                ephemeral=True
            )
            return

    if pitch is not None:
        if -12.0 <= pitch <= 12.0:
            current_settings['pitch'] = pitch
        else:
            await interaction.response.send_message(
                "❌ Pitch must be between -12 and +12 semitones",
                ephemeral=True
            )
            return

    # Save settings
    user_settings[user_id] = current_settings

    # Show current settings
    embed = discord.Embed(
        title="⚙️ TTS Settings",
        color=discord.Color.purple()
    )

    embed.add_field(name="🔊 Speed", value=f"{current_settings['speed']:.1f}x", inline=True)
    embed.add_field(name="🎵 Pitch", value=f"{current_settings['pitch']:+.1f}st", inline=True)

    embed.description = (
        "Use `/settings speed:1.5 pitch:2` to update both values\n"
        "Use `/tts` to apply these settings"
    )

    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.tree.command(name="preview", description="Preview a voice")
@app_commands.describe(voice="Voice ID or provider:voice format")
async def preview(interaction: discord.Interaction, voice: str):
    """Generate a preview for the selected voice"""
    await tts(interaction, "Hello, this is a preview of my voice.", voice, preview=True)

@bot.tree.command(name="providers", description="Check available TTS providers")
async def providers(interaction: discord.Interaction):
    """Show available TTS providers and their status"""

    embed = discord.Embed(
        title="🤖 TTS Providers",
        color=discord.Color.orange()
    )

    # Check TikTok
    try:
        import requests
        response = requests.get(f"{TIKTOK_ENDPOINT}/api/status")
        if response.status_code == 200:
            embed.add_field(name="🎭 TikTok TTS", value="✅ Online", inline=True)
        else:
            embed.add_field(name="🎭 TikTok TTS", value="❌ Offline", inline=True)
    except:
        embed.add_field(name="🎭 TikTok TTS", value="❌ Error", inline=True)

    # Check Google
    if os.getenv('GOOGLE_APPLICATION_CREDENTIALS'):
        embed.add_field(name="🔊 Google Cloud TTS", value="✅ Configured", inline=True)
    else:
        embed.add_field(name="🔊 Google Cloud TTS", value="❌ Not configured", inline=True)

    # Check Azure
    if os.getenv('AZURE_SPEECH_KEY') and os.getenv('AZURE_SPEECH_REGION'):
        embed.add_field(name="💎 Azure Speech", value="✅ Configured", inline=True)
    else:
        embed.add_field(name="💎 Azure Speech", value="❌ Not configured", inline=True)

    await interaction.response.send_message(embed=embed, ephemeral=True)

def main():
    """Run the Discord bot"""
    if not DISCORD_TOKEN:
        print("Error: DISCORD_TOKEN environment variable not set")
        return

    if not check_service_availability():
        print("Warning: No TTS providers available")

    print("Starting Discord TTS Bot...")
    bot.run(DISCORD_TOKEN)

if __name__ == "__main__":
    main()