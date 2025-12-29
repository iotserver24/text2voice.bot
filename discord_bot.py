import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
import asyncio
from io import BytesIO
from functions import (
    generate_audio, check_service_availability, all_voices_list, all_voices_map,
    get_voice_provider, preview_voice
)

load_dotenv()

# Discord Bot Configuration
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
DISCORD_PREFIX = '!'

# Initialize Discord bot
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=DISCORD_PREFIX, intents=intents)

# Store user settings
user_settings = {}

class VoiceSelectView(discord.ui.View):
    """View for voice selection"""
    def __init__(self, text, author_id):
        super().__init__(timeout=60)
        self.text = text
        self.author_id = author_id
        
        # Create voice buttons (limit to 25 for Discord)
        for i, voice in enumerate(all_voices_list[:25]):
            voice_key = str(i + 1)
            button = discord.ui.Button(
                label=voice[:50],  # Truncate long labels
                custom_id=f"voice_{voice_key}"
            )
            button.callback = self.voice_callback
            self.add_item(button)
    
    async def voice_callback(self, interaction: discord.Interaction):
        """Handle voice selection"""
        voice_key = interaction.data['custom_id'].replace('voice_', '')
        
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                "❌ You can't use this menu!",
                ephemeral=True
            )
            return
        
        if voice_key in all_voices_map:
            voice_id = all_voices_map[voice_key]
            provider = get_voice_provider(voice_key)
            
            # Get user settings
            settings = user_settings.get(interaction.user.id, {
                'speed': 1.0,
                'pitch': 0.0,
                'format': 'mp3'
            })
            
            await interaction.response.defer()
            
            # Generate audio
            audio_data = generate_audio(
                text=self.text,
                voice=voice_id,
                provider=provider,
                speed=settings['speed'],
                pitch=settings['pitch'],
                format=settings['format']
            )
            
            if audio_data:
                # Send audio file
                audio_file = discord.File(
                    BytesIO(audio_data),
                    filename=f"tts.{settings['format']}"
                )
                
                await interaction.followup.send(
                    f"🎵 Generated using {provider.title()} TTS",
                    file=audio_file
                )
            else:
                await interaction.followup.send(
                    "❌ Failed to generate audio. Please try again.",
                    ephemeral=True
                )

class SettingsView(discord.ui.View):
    """View for settings configuration"""
    def __init__(self, author_id):
        super().__init__(timeout=60)
        self.author_id = author_id
    
    @discord.ui.select(
        placeholder="Select speech speed",
        options=[
            discord.SelectOption(label="0.5x (Very Slow)", value="0.5"),
            discord.SelectOption(label="0.75x (Slow)", value="0.75"),
            discord.SelectOption(label="1.0x (Normal)", value="1.0"),
            discord.SelectOption(label="1.25x (Fast)", value="1.25"),
            discord.SelectOption(label="1.5x (Faster)", value="1.5"),
            discord.SelectOption(label="2.0x (Very Fast)", value="2.0"),
        ]
    )
    async def speed_select(self, interaction: discord.Interaction, select: discord.ui.Select):
        """Handle speed selection"""
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                "❌ You can't use this menu!",
                ephemeral=True
            )
            return
        
        if interaction.user.id not in user_settings:
            user_settings[interaction.user.id] = {}
        
        user_settings[interaction.user.id]['speed'] = float(select.values[0])
        await interaction.response.send_message(
            f"✅ Speed set to {select.values[0]}x",
            ephemeral=True
        )
    
    @discord.ui.select(
        placeholder="Select voice pitch",
        options=[
            discord.SelectOption(label="Low (-5)", value="-5"),
            discord.SelectOption(label="Lower (-2)", value="-2"),
            discord.SelectOption(label="Normal (0)", value="0"),
            discord.SelectOption(label="Higher (+2)", value="2"),
            discord.SelectOption(label="High (+5)", value="5"),
        ]
    )
    async def pitch_select(self, interaction: discord.Interaction, select: discord.ui.Select):
        """Handle pitch selection"""
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                "❌ You can't use this menu!",
                ephemeral=True
            )
            return
        
        if interaction.user.id not in user_settings:
            user_settings[interaction.user.id] = {}
        
        user_settings[interaction.user.id]['pitch'] = float(select.values[0])
        await interaction.response.send_message(
            f"✅ Pitch set to {select.values[0]}",
            ephemeral=True
        )
    
    @discord.ui.select(
        placeholder="Select audio format",
        options=[
            discord.SelectOption(label="MP3", value="mp3"),
            discord.SelectOption(label="OGG", value="ogg"),
            discord.SelectOption(label="WAV", value="wav"),
        ]
    )
    async def format_select(self, interaction: discord.Interaction, select: discord.ui.Select):
        """Handle format selection"""
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                "❌ You can't use this menu!",
                ephemeral=True
            )
            return
        
        if interaction.user.id not in user_settings:
            user_settings[interaction.user.id] = {}
        
        user_settings[interaction.user.id]['format'] = select.values[0]
        await interaction.response.send_message(
            f"✅ Format set to {select.values[0].upper()}",
            ephemeral=True
        )

@bot.event
async def on_ready():
    """Bot ready event"""
    print(f'🤖 Discord TTS Bot is ready! Logged in as {bot.user}')
    
    # Check service availability
    services = check_service_availability()
    print("\n🔍 Service Status:")
    for service, available in services.items():
        status = "✅" if available else "❌"
        print(f"  {status} {service.title()}: {'Available' if available else 'Unavailable'}")

@bot.command(name='tts')
async def tts(ctx, *, text: str):
    """Convert text to speech"""
    # Check text length
    if len(text.encode('utf-8')) > 300:
        await ctx.send("⚠️ Text too long! Please keep it under 300 bytes.")
        return
    
    # Create voice selection view
    view = VoiceSelectView(text, ctx.author.id)
    
    await ctx.send(
        "🎙️ **Select a voice:**\n\n"
        "Choose from our available voices:",
        view=view
    )

@bot.command(name='settings')
async def settings(ctx):
    """Configure voice settings"""
    # Get current settings
    settings = user_settings.get(ctx.author.id, {
        'speed': 1.0,
        'pitch': 0.0,
        'format': 'mp3'
    })
    
    view = SettingsView(ctx.author.id)
    
    await ctx.send(
        f"⚙️ **Voice Settings:**\n\n"
        f"• Current Speed: {settings['speed']}x\n"
        f"• Current Pitch: {settings['pitch']}\n"
        f"• Current Format: {settings['format'].upper()}\n\n"
        "Use the dropdown menus below to change settings:",
        view=view
    )

@bot.command(name='preview')
async def preview(ctx):
    """Preview available voices"""
    # Create a simple preview with first few voices
    embed = discord.Embed(
        title="🎤 Voice Preview",
        description="Use the `!tts` command with a short text to preview voices"
    )
    
    embed.add_field(
        name="Available Providers",
        value="• 🎵 TikTok TTS\n• 🌐 Google Cloud TTS\n• 🔊 Azure Speech",
        inline=False
    )
    
    embed.add_field(
        name="How to Preview",
        value="1. Use `!tts Hello world`\n2. Select a voice from the menu\n3. Listen to the result!",
        inline=False
    )
    
    await ctx.send(embed=embed)

@bot.command(name='providers')
async def providers(ctx):
    """Check available TTS providers"""
    services = check_service_availability()
    
    embed = discord.Embed(
        title="🔍 TTS Provider Status",
        color=discord.Color.blue()
    )
    
    if services.get('tiktok'):
        embed.add_field(name="TikTok TTS", value="✅ Available", inline=False)
    else:
        embed.add_field(name="TikTok TTS", value="❌ Unavailable", inline=False)
    
    if services.get('google'):
        embed.add_field(name="Google Cloud TTS", value="✅ Available", inline=False)
    else:
        embed.add_field(name="Google Cloud TTS", value="❌ Not configured", inline=False)
    
    if services.get('azure'):
        embed.add_field(name="Azure Speech", value="✅ Available", inline=False)
    else:
        embed.add_field(name="Azure Speech", value="❌ Not configured", inline=False)
    
    await ctx.send(embed=embed)

@bot.command(name='help')
async def help(ctx):
    """Show help message"""
    embed = discord.Embed(
        title="🤖 Multi-Provider TTS Bot Help",
        color=discord.Color.green()
    )
    
    embed.add_field(
        name="Commands",
        value=(
            "• `!tts <text>` - Convert text to speech\n"
            "• `!settings` - Configure voice settings\n"
            "• `!preview` - Learn about voice preview\n"
            "• `!providers` - Check available providers\n"
            "• `!help` - Show this help message"
        ),
        inline=False
    )
    
    embed.add_field(
        name="Features",
        value=(
            "• Multiple TTS providers (TikTok, Google, Azure)\n"
            "• Customizable speed, pitch, and format\n"
            "• Voice preview functionality\n"
            "• Support for multiple languages"
        ),
        inline=False
    )
    
    embed.set_footer(text="Made with ❤️ using Discord.py")
    
    await ctx.send(embed=embed)

def run_discord_bot():
    """Run the Discord bot"""
    if not DISCORD_TOKEN:
        print("❌ Discord token not found. Please set DISCORD_TOKEN environment variable.")
        return
    
    bot.run(DISCORD_TOKEN)

if __name__ == '__main__':
    run_discord_bot()
