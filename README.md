# Enhanced Multi-Platform TTS Bot 🤖🎙️

Welcome to the **Enhanced Multi-Platform TTS Bot** - a powerful text-to-speech solution that supports multiple providers, platforms, and advanced features!

## ✨ Features

### 🎤 Multiple TTS Providers
- **TikTok TTS** (Free, 45+ voices including character voices)
- **Google Cloud TTS** (High-quality WaveNet voices)
- **OpenAI TTS** (Natural sounding voices)
- **Amazon Polly** (Cloud-based TTS service)
- **Azure Speech Services** (Microsoft's TTS solution)
- **Local TTS** (Offline support with pyttsx3)

### 🤖 Multi-Platform Support
- **Telegram Bot** (Enhanced with new commands)
- **Discord Bot** (Slash commands and buttons)
- **REST API** (Web integration support)
- **Standalone Server** (API endpoints for custom applications)

### 🎛️ Advanced Features
- **SSML Support** (Advanced speech formatting)
- **Voice Preview** (Test voices before using)
- **Speed & Pitch Control** (Customize speech parameters)
- **Batch Processing** (Multiple text conversion)
- **Multi-Language Support** (30+ languages)
- **Configuration Management** (JSON + Environment variables)
- **Logging & Monitoring** (Comprehensive error tracking)

## 📋 Requirements

- Python 3.8+
- See `requirements.txt` for all dependencies

## 🚀 Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Harshit-shrivastav/TikTok-TTS-Bot.git
   cd TikTok-TTS-Bot
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the bot:**
   ```bash
   # Copy example configuration
   cp config.example.json config.json

   # Edit config.json with your credentials
   # Or set environment variables (recommended for production)
   ```

4. **Set up credentials:**

   **Required for Telegram:**
   ```bash
   export TELEGRAM_API_ID="your_api_id"
   export TELEGRAM_API_HASH="your_api_hash"
   export TELEGRAM_BOT_TOKEN="your_bot_token"
   ```

   **Optional for Discord:**
   ```bash
   export DISCORD_BOT_TOKEN="your_discord_token"
   export DISCORD_GUILD_ID="your_guild_id"
   ```

   **Optional TTS Providers:**
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="/path/to/google-credentials.json"
   export OPENAI_API_KEY="your_openai_api_key"
   export AWS_ACCESS_KEY_ID="your_aws_key"
   export AWS_SECRET_ACCESS_KEY="your_aws_secret"
   export AZURE_SPEECH_SUBSCRIPTION_KEY="your_azure_key"
   ```

## 🎮 Usage

### Telegram Bot

Run the enhanced Telegram bot:
```bash
python enhanced_main.py
```

**Available commands:**
- `/start` - Welcome message with provider info
- `/provider` - Switch between TTS providers
- `/voices` - Show available voices for current provider
- `/speed <number>` - Set speech speed (0.5-2.0)
- `/preview <voice>` - Preview voice with sample text
- `/help` - Show comprehensive help

### Discord Bot

Run the Discord bot:
```bash
python discord_bot.py
```

**Available commands:**
- `!start` - Show welcome message
- `!tts <text>` - Convert text to speech
- `!voice` - Show available voices
- `!provider [name]` - Switch or show providers
- `!preview <voice>` - Preview a voice
- `!speed <number>` - Set speech speed
- `!help` - Show help message

### REST API Server

Enable API server in `config.json`:
```json
{
  "server": {
    "enabled": true,
    "host": "0.0.0.0",
    "port": 8080
  }
}
```

Run the API server:
```bash
python api_server.py
```

**API Endpoints:**
- `GET /` - API information
- `GET /health` - Health check
- `GET /providers` - List available providers
- `POST /providers/switch` - Switch provider
- `GET /voices` - Show available voices
- `POST /tts` - Convert text to speech
- `POST /tts/batch` - Batch conversion
- `GET /stats` - API statistics

**Example API usage:**
```bash
curl -X POST "http://localhost:8080/tts" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello world!", "voice": "1", "provider": "google"}'
```

## 🔧 Configuration

### Configuration Options

```json
{
  "tts": {
    "default_provider": "tiktok",
    "text_byte_limit": 300,
    "audio_format": "mp3",
    "speed": 1.0,
    "pitch": 0.0
  },
  "features": {
    "voice_preview": true,
    "batch_processing": true,
    "ssml_support": true,
    "speed_control": true,
    "pitch_control": true
  },
  "server": {
    "enabled": false,
    "host": "0.0.0.0",
    "port": 8080
  },
  "logging": {
    "level": "INFO",
    "file": "bot.log",
    "console": true
  }
}
```

### SSML Support

The enhanced bot supports SSML for advanced speech formatting:

```xml
<speak>
  <emphasis level="strong">Hello world!</emphasis>
  <break time="500ms"/>
  <prosody rate="slow" pitch="-10%">This is spoken slowly and lower.</prosody>
</speak>
```

### Voice Providers Details

| Provider | Voices | Languages | SSML | Cost |
|----------|--------|-----------|------|------|
| TikTok | 45+ | 15+ | Limited | Free |
| Google | 100+ | 50+ | Full | Paid |
| OpenAI | 6 | English | Limited | Paid |
| Amazon Polly | 100+ | 30+ | Full | Paid |
| Azure | 100+ | 40+ | Full | Paid |
| Local | System | System | No | Free |

## 📚 API Documentation

### Text-to-Speech Request

```json
{
  "text": "Your text here",
  "voice": "1",
  "provider": "google",
  "speed": 1.0,
  "pitch": 0.0,
  "format": "mp3"
}
```

### Response

Returns audio file stream with specified format.

### Batch Processing

```json
{
  "texts": ["Hello", "World", "How are you?"],
  "voice": "1",
  "provider": "tiktok",
  "speed": 1.0
}
```

## 🛠️ Development

### Project Structure

```
├── main.py                 # Original bot (for compatibility)
├── enhanced_main.py        # Enhanced Telegram bot
├── discord_bot.py          # Discord bot implementation
├── api_server.py           # REST API server
├── functions.py            # Original functions
├── enhanced_functions.py   # Enhanced TTS providers
├── config.py               # Configuration management
├── ssml_processor.py       # SSML processing utilities
├── requirements.txt        # Python dependencies
├── config.json            # Configuration file
└── README.md              # This file
```

### Adding New Providers

1. Create a new class inheriting from `TTSProvider`
2. Implement `generate_audio()` and `get_available_voices()` methods
3. Add provider initialization in `TTSManager._initialize_providers()`
4. Update configuration schema

### Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

**Areas for contribution:**
- Additional TTS providers
- New bot platforms (Slack, Teams, etc.)
- Voice cloning features
- Language detection
- Audio post-processing
- UI/UX improvements

## 🔍 Troubleshooting

### Common Issues

1. **Bot not responding:**
   - Check API credentials in config
   - Verify bot token is valid
   - Check logs for errors

2. **TTS provider errors:**
   - Ensure provider is properly configured
   - Check API keys and credentials
   - Verify internet connectivity

3. **Audio generation fails:**
   - Check text length limits
   - Verify voice number is valid
   - Check provider status

### Debug Mode

Enable debug logging:
```json
{
  "logging": {
    "level": "DEBUG",
    "console": true
  }
}
```

## 📝 License

This project is licensed under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- Original TikTok TTS API provider
- Telethon for Telegram bot framework
- Discord.py for Discord support
- FastAPI for REST API
- All TTS providers for their services

---

⭐ **If you found this project helpful, please give it a star!**

**Made with ❤️ by Harshit Shrivastav**

🚀 **Happy coding!**
