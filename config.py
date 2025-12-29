import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for the TTS Bot"""
    
    # Telegram Configuration
    API_ID = os.environ.get('API_ID')
    API_HASH = os.environ.get('API_HASH')
    BOT_TOKEN = os.environ.get('BOT_TOKEN')
    
    # TikTok TTS Configuration
    ENDPOINT = 'https://tiktok-tts.weilnet.workers.dev'
    
    # Text Processing
    TEXT_BYTE_LIMIT = 300
    AUDIO_FORMAT = 'mp3'
    
    # Additional TTS Providers (Optional)
    GOOGLE_TTS_API_KEY = os.environ.get('GOOGLE_TTS_API_KEY')
    AZURE_SPEECH_KEY = os.environ.get('AZURE_SPEECH_KEY')
    AWS_ACCESS_KEY = os.environ.get('AWS_ACCESS_KEY')
    AWS_SECRET_KEY = os.environ.get('AWS_SECRET_KEY')
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        required = ['API_ID', 'API_HASH', 'BOT_TOKEN']
        missing = [attr for attr in required if not getattr(cls, attr)]
        
        if missing:
            raise ValueError(f"Missing required environment variables: {missing}")
        
        return True
