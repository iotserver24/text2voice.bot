import os
from typing import Dict, Any
import json

class Config:
    """Configuration manager for the TTS Bot"""

    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file and environment variables"""
        # Default configuration
        default_config = {
            "telegram": {
                "api_id": os.environ.get('TELEGRAM_API_ID', ''),
                "api_hash": os.environ.get('TELEGRAM_API_HASH', ''),
                "bot_token": os.environ.get('TELEGRAM_BOT_TOKEN', '')
            },
            "discord": {
                "bot_token": os.environ.get('DISCORD_BOT_TOKEN', ''),
                "guild_id": os.environ.get('DISCORD_GUILD_ID', '')
            },
            "tts": {
                "default_provider": "tiktok",
                "text_byte_limit": 300,
                "audio_format": "mp3",
                "tiktok_endpoint": "https://tiktok-tts.weilnet.workers.dev"
            },
            "google_tts": {
                "credentials_path": os.environ.get('GOOGLE_APPLICATION_CREDENTIALS', ''),
                "enabled": bool(os.environ.get('GOOGLE_APPLICATION_CREDENTIALS'))
            },
            "openai_tts": {
                "api_key": os.environ.get('OPENAI_API_KEY', ''),
                "enabled": bool(os.environ.get('OPENAI_API_KEY'))
            },
            "aws_polly": {
                "access_key_id": os.environ.get('AWS_ACCESS_KEY_ID', ''),
                "secret_access_key": os.environ.get('AWS_SECRET_ACCESS_KEY', ''),
                "region": os.environ.get('AWS_REGION', 'us-east-1'),
                "enabled": bool(os.environ.get('AWS_ACCESS_KEY_ID') and os.environ.get('AWS_SECRET_ACCESS_KEY'))
            },
            "azure_speech": {
                "subscription_key": os.environ.get('AZURE_SPEECH_SUBSCRIPTION_KEY', ''),
                "service_region": os.environ.get('AZURE_SERVICE_REGION', 'eastus'),
                "enabled": bool(os.environ.get('AZURE_SPEECH_SUBSCRIPTION_KEY'))
            },
            "features": {
                "voice_preview": True,
                "batch_processing": False,
                "ssml_support": False,
                "speed_control": True,
                "pitch_control": False,
                "voice_cloning": False
            },
            "server": {
                "host": "0.0.0.0",
                "port": 8080,
                "enabled": False
            },
            "logging": {
                "level": "INFO",
                "file": "bot.log",
                "console": True
            }
        }

        # Try to load from file
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    file_config = json.load(f)
                    default_config.update(file_config)
            except Exception as e:
                print(f"Error loading config file: {e}")

        return default_config

    def save_config(self):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print(f"Error saving config file: {e}")

    def get(self, key: str, default=None) -> Any:
        """Get configuration value using dot notation"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key: str, value: Any):
        """Set configuration value using dot notation"""
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self.save_config()

    def update_from_env(self):
        """Update configuration from environment variables"""
        env_mappings = {
            'TELEGRAM_API_ID': 'telegram.api_id',
            'TELEGRAM_API_HASH': 'telegram.api_hash',
            'TELEGRAM_BOT_TOKEN': 'telegram.bot_token',
            'DISCORD_BOT_TOKEN': 'discord.bot_token',
            'DISCORD_GUILD_ID': 'discord.guild_id',
            'GOOGLE_APPLICATION_CREDENTIALS': 'google_tts.credentials_path',
            'OPENAI_API_KEY': 'openai_tts.api_key',
            'AWS_ACCESS_KEY_ID': 'aws_polly.access_key_id',
            'AWS_SECRET_ACCESS_KEY': 'aws_polly.secret_access_key',
            'AWS_REGION': 'aws_polly.region',
            'AZURE_SPEECH_SUBSCRIPTION_KEY': 'azure_speech.subscription_key',
            'AZURE_SERVICE_REGION': 'azure_speech.service_region',
            'DEFAULT_TTS_PROVIDER': 'tts.default_provider',
            'TEXT_BYTE_LIMIT': 'tts.text_byte_limit',
            'AUDIO_FORMAT': 'tts.audio_format'
        }

        for env_var, config_key in env_mappings.items():
            value = os.environ.get(env_var)
            if value is not None:
                # Convert to appropriate type
                if config_key.endswith('_enabled'):
                    value = bool(value)
                elif config_key.endswith('_limit') or config_key.endswith('_port'):
                    try:
                        value = int(value)
                    except ValueError:
                        continue

                self.set(config_key, value)

# Global config instance
config = Config()