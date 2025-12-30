# Enhanced Multi-Provider TTS Bot 🤖🎙️

Welcome to the Enhanced Multi-Provider TTS Bot! This powerful bot converts text messages into high-quality speech using multiple TTS providers and sends the audio back to the user. Now supporting both Telegram and Discord platforms!

## Features ✨

### 🎭 Multiple TTS Providers
- **TikTok TTS** - 45+ unique voices including characters and singing voices
- **Google Cloud TTS** - Professional WaveNet voices in 15+ languages
- **Azure Speech Services** - Neural voices with natural prosody

### 🤖 Multi-Platform Support
- **Telegram Bot** - Full-featured with inline buttons and settings
- **Discord Bot** - Slash commands with rich embeds
- Auto-fallback between providers for reliability

### 🎛️ Advanced Controls
- **Voice Preview** - Test voices before conversion
- **Speech Rate** - Adjust speed from 0.5x to 2.0x
- **Pitch Control** - Modify pitch from -12 to +12 semitones
- **SSML Support** - Advanced speech markup for fine control

### 🌍 Languages & Voices
- 60+ voice options across 15+ languages
- English (US, UK, AU), French, German, Spanish, Italian, Portuguese, Japanese, Korean, Indonesian, and more
- Character voices (Ghostface, Chewbacca, C-3PO, Stitch, Stormtrooper, Rocket)
- Singing voices and special effects

## Requirements 🛠️

- Python 3.8 or higher
- Required libraries (see requirements.txt)

## Installation and Usage 🚀

### Option 1: Telegram Bot

1. Clone this repository:

    ```bash
    git clone https://github.com/Harshit-shrivastav/TikTok-TTS-Bot.git
    cd TikTok-TTS-Bot
    ```

2. Install the required dependencies:

    ```bash
    pip install -r requirements.txt
    ```

3. Set up your Telegram bot:

    - Create a new bot using [@BotFather](https://t.me/botfather) on Telegram
    - Get your `API_ID` and `API_HASH` from [my.telegram.com](https://my.telegram.org)
    - Set the following environment variables:

    ```bash
    export API_ID="your_api_id"
    export API_HASH="your_api_hash"
    export BOT_TOKEN="your_bot_token"
    ```

4. (Optional) Configure additional TTS providers:

    **For Google Cloud TTS:**
    ```bash
    export GOOGLE_APPLICATION_CREDENTIALS="path/to/service-account.json"
    ```

    **For Azure Speech Services:**
    ```bash
    export AZURE_SPEECH_KEY="your_azure_key"
    export AZURE_SPEECH_REGION="your_azure_region"
    ```

5. Run the Telegram bot:

    ```bash
    python main.py
    ```

### Option 2: Discord Bot

1. Follow steps 1-2 from above

2. Set up your Discord bot:

    - Create a new application at [Discord Developer Portal](https://discord.com/developers/applications)
    - Create a bot and enable Message Content Intent
    - Set the following environment variables:

    ```bash
    export DISCORD_TOKEN="your_discord_bot_token"
    # Optional: For server-specific setup
    export DISCORD_GUILD_ID="your_server_id"
    ```
    Also configure the optional TTS providers as shown above.

3. Run the Discord bot:

    ```bash
    python discord_bot.py
    ```

## Commands 🤖

### Telegram Commands
- `/start` - Start the bot and see welcome message
- `/settings` - Adjust speech rate and pitch
- `/help` - Show all available commands and features
- Simply send any text to convert it to speech!

### Discord Slash Commands
- `/tts` - Convert text to speech with optional voice selection
- `/voices` - List all available voices
- `/settings` - Configure speech speed and pitch
- `/preview` - Preview a specific voice
- `/providers` - Check TTS provider status

## Advanced Features 🎯

### SSML Support
For advanced control over speech synthesis, you can use SSML (Speech Synthesis Markup Language):

```xml
<speak>
    <prosody rate="1.2">This text is spoken 20% faster.</prosody>
    <break time="500ms"/>
    <emphasis>Important information here!</emphasis>
    <prosody pitch="+5st">This is higher pitched.</prosody>
</speak>
```

### Voice Selection Format
- **TikTok**: Use voice numbers 1-45
- **Google**: Use format `google:en-US-Wavenet-D`
- **Azure**: Use format `azure:en-US-AriaNeural`

### Provider Fallback
The bot automatically falls back to alternative providers if your preferred provider is unavailable, ensuring reliable service.

## Environment Variables 📋

### Required for Telegram
- `API_ID` - Telegram API ID
- `API_HASH` - Telegram API Hash
- `BOT_TOKEN` - Telegram bot token

### Required for Discord
- `DISCORD_TOKEN` - Discord bot token
- `DISCORD_GUILD_ID` - (Optional) Server ID for instant command updates

### Optional TTS Providers
- `GOOGLE_APPLICATION_CREDENTIALS` - Path to Google Cloud service account JSON
- `AZURE_SPEECH_KEY` - Azure Speech Services subscription key
- `AZURE_SPEECH_REGION` - Azure Speech Services region (default: eastus)

## Troubleshooting 🔧

### Common Issues

1. **Bot doesn't start**: Check your environment variables and tokens
2. **Google TTS not working**: Verify service account JSON path and permissions
3. **Azure TTS not working**: Check your subscription key and region
4. **Audio generation fails**: Ensure you have internet connection and the TTS service is available

### Debug Mode
Set the `DEBUG=1` environment variable to see detailed logging:

```bash
DEBUG=1 python main.py
```

## Contributing 🤝

Contributions are welcome! Here are some ideas:
- Add support for more TTS providers
- Implement voice cloning features
- Add more platforms (Slack, Teams, etc.)
- Create a web interface
- Add voice effects and audio processing

When contributing, please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License 📝

This project is licensed under the [MIT License](LICENSE).

## Acknowledgments 🙏

- TikTok TTS API provider
- Google Cloud Text-to-Speech
- Microsoft Azure Speech Services
- All contributors and users of this bot

---

Feel free to ⭐ this repository if you found it helpful! Join our community for updates and support. Happy coding! 🚀
