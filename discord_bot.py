import discord
import asyncio
import io
from discord.ext import commands
from enhanced_functions import TTSManager
from config import config

class DiscordTTSBot(commands.Bot):
    """Enhanced Discord Bot for TTS functionality"""

    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True

        super().__init__(
            command_prefix='!',
            intents=intents,
            help_command=None
        )

        self.tts_manager = TTSManager(config.config)
        self.user_text = {}

    async def on_ready(self):
        """Called when the bot is ready"""
        print(f'{self.user} has connected to Discord!')
        print(f'Available TTS providers: {self.tts_manager.get_available_providers()}')
        print(f'Current provider: {self.tts_manager.get_provider().name}')

    @commands.command(name='start', help='Start the bot and see available commands')
    async def start(self, ctx):
        """Send welcome message"""
        embed = discord.Embed(
            title="🤖 TTS Bot",
            description="Convert text to speech using multiple providers!",
            color=discord.Color.blue()
        )

        embed.add_field(name="Available Commands", value=(
            "`!tts <text>` - Convert text to speech\n"
            "`!voice` - Show available voices\n"
            "`!provider` - Switch TTS provider\n"
            "`!preview <voice>` - Preview a voice\n"
            "`!speed <number>` - Set speech speed (0.5-2.0)\n"
            "`!help` - Show this help message"
        ), inline=False)

        embed.add_field(name="Current Settings", value=(
            f"Provider: **{self.tts_manager.get_provider().name}**\n"
            f"Speed: **{config.get('tts.speed', 1.0)}**"
        ), inline=False)

        await ctx.send(embed=embed)

    @commands.command(name='tts', help='Convert text to speech')
    async def text_to_speech(self, ctx, *, text: str = None):
        """Convert text to speech"""
        if not text:
            await ctx.send("Please provide text to convert. Usage: `!tts <text>`")
            return

        # Check text length
        if len(text.encode('utf-8')) > config.get('tts.text_byte_limit', 300):
            await ctx.send(f"Text must not be over {config.get('tts.text_byte_limit')} UTF-8 characters.")
            return

        # Show available voices if user hasn't selected one
        self.user_text[ctx.author.id] = text

        voices_list = self.tts_manager.get_current_voices_list()
        if not voices_list:
            await ctx.send("No voices available for current provider.")
            return

        # Create voice selection buttons
        view = VoiceSelectionView(self, ctx.author.id)

        embed = discord.Embed(
            title="Select a Voice",
            description=f"Your text: \"{text[:100]}{'...' if len(text) > 100 else ''}\"",
            color=discord.Color.green()
        )

        await ctx.send(embed=embed, view=view)

    @commands.command(name='voice', help='Show available voices')
    async def show_voices(self, ctx):
        """Show available voices for current provider"""
        voices_list = self.tts_manager.get_current_voices_list()
        provider_name = self.tts_manager.get_provider().name

        embed = discord.Embed(
            title=f"Available Voices for {provider_name}",
            color=discord.Color.purple()
        )

        # Group voices by 10 per field
        for i in range(0, len(voices_list), 10):
            voices_chunk = voices_list[i:i+10]
            voice_text = "\n".join(voices_chunk)
            embed.add_field(
                name=f"Voices {i+1}-{min(i+10, len(voices_list))}",
                value=f"```\n{voice_text}\n```",
                inline=False
            )

        await ctx.send(embed=embed)

    @commands.command(name='provider', help='Switch TTS provider')
    async def switch_provider(self, ctx, provider_name: str = None):
        """Switch between TTS providers"""
        available_providers = self.tts_manager.get_available_providers()

        if not provider_name:
            embed = discord.Embed(
                title="Available TTS Providers",
                color=discord.Color.orange()
            )

            for provider in available_providers:
                status = "✅ Current" if provider == self.tts_manager.get_provider().name else "Available"
                embed.add_field(name=provider.capitalize(), value=status, inline=True)

            embed.set_footer(text="Usage: `!provider <provider_name>`")
            await ctx.send(embed=embed)
            return

        if provider_name.lower() in available_providers:
            if self.tts_manager.set_provider(provider_name.lower()):
                await ctx.send(f"✅ Switched to **{provider_name.capitalize()}** TTS provider!")
            else:
                await ctx.send("❌ Failed to switch provider.")
        else:
            await ctx.send(f"❌ Provider '{provider_name}' not available. Available: {', '.join(available_providers)}")

    @commands.command(name='preview', help='Preview a voice')
    async def preview_voice(self, ctx, voice_num: str = None):
        """Preview a voice with sample text"""
        if not voice_num or voice_num not in self.tts_manager.get_current_voices():
            await ctx.send("Please provide a valid voice number. Use `!voice` to see available voices.")
            return

        sample_text = "Hello, this is a preview of how this voice sounds."

        await ctx.send(f"🔊 Generating preview for voice {voice_num}...")

        audio_data = await self.tts_manager.generate_audio(
            sample_text,
            voice_num,
            speed=config.get('tts.speed', 1.0)
        )

        if audio_data:
            audio_file = discord.File(io.BytesIO(audio_data), filename=f"voice_{voice_num}_preview.mp3")
            await ctx.send(file=audio_file)
        else:
            await ctx.send("❌ Failed to generate preview.")

    @commands.command(name='speed', help='Set speech speed')
    async def set_speed(self, ctx, speed: float = None):
        """Set speech speed"""
        if speed is None:
            current_speed = config.get('tts.speed', 1.0)
            await ctx.send(f"Current speed: **{current_speed}**. Usage: `!speed <number>` (0.5-2.0)")
            return

        if 0.5 <= speed <= 2.0:
            config.set('tts.speed', speed)
            await ctx.send(f"✅ Speech speed set to **{speed}**")
        else:
            await ctx.send("❌ Speed must be between 0.5 and 2.0")

    @commands.command(name='help', help='Show help message')
    async def help_command(self, ctx):
        """Show help message"""
        embed = discord.Embed(
            title="🤖 TTS Bot Help",
            description="Advanced Text-to-Speech bot with multiple providers",
            color=discord.Color.blue()
        )

        commands_list = [
            ("!start", "Show welcome message"),
            ("!tts <text>", "Convert text to speech"),
            ("!voice", "Show available voices"),
            ("!provider [name]", "Switch or show TTS providers"),
            ("!preview <voice>", "Preview a voice"),
            ("!speed <number>", "Set speech speed (0.5-2.0)"),
            ("!help", "Show this help message")
        ]

        for cmd, desc in commands_list:
            embed.add_field(name=cmd, value=desc, inline=False)

        embed.set_footer(text="Made with ❤️ by Harshit Shrivastav")
        await ctx.send(embed=embed)

    async def process_voice_selection(self, user_id: int, voice_num: str):
        """Process voice selection and generate audio"""
        if user_id not in self.user_text:
            return None

        text = self.user_text[user_id]

        # Generate audio
        audio_data = await self.tts_manager.generate_audio(
            text,
            voice_num,
            speed=config.get('tts.speed', 1.0)
        )

        # Clean up stored text
        del self.user_text[user_id]

        return audio_data

class VoiceSelectionView(discord.ui.View):
    """Voice selection view with buttons"""

    def __init__(self, bot, user_id):
        super().__init__(timeout=60)
        self.bot = bot
        self.user_id = user_id

        # Create voice buttons (limit to first 20 for usability)
        voices_map = self.bot.tts_manager.get_current_voices()
        for i, (voice_num, voice_id) in enumerate(list(voices_map.items())[:20]):
            self.add_item(VoiceButton(voice_num, voice_id, i // 5))

class VoiceButton(discord.ui.Button):
    """Single voice selection button"""

    def __init__(self, voice_num, voice_id, row):
        super().__init__(
            label=f"Voice {voice_num}",
            style=discord.ButtonStyle.primary,
            row=row
        )
        self.voice_num = voice_num
        self.voice_id = voice_id

    async def callback(self, interaction: discord.Interaction):
        """Handle button click"""
        if interaction.user.id != self.view.user_id:
            await interaction.response.send_message("This is not for you!", ephemeral=True)
            return

        await interaction.response.defer()

        # Generate audio
        audio_data = await self.view.bot.process_voice_selection(self.view.user_id, self.voice_num)

        if audio_data:
            audio_file = discord.File(io.BytesIO(audio_data), filename=f"tts_audio_{self.voice_num}.mp3")
            await interaction.followup.send("🔊 Here's your audio:", file=audio_file)
        else:
            await interaction.followup.send("❌ Failed to generate audio. Please try again.")

def main():
    """Main function to run the Discord bot"""
    bot_token = config.get('discord.bot_token')

    if not bot_token:
        print("Discord bot token not configured. Please set DISCORD_BOT_TOKEN environment variable.")
        return

    bot = DiscordTTSBot()

    try:
        bot.run(bot_token)
    except discord.errors.LoginFailure:
        print("Invalid Discord bot token. Please check your configuration.")
    except Exception as e:
        print(f"Error running Discord bot: {e}")

if __name__ == "__main__":
    main()