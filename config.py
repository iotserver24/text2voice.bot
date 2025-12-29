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
    
    # Text Processing
    TEXT_BYTE_LIMIT = 300
    MAX_TEXT_LENGTH = 3000
    AUDIO_FORMAT = 'mp3'
    
    # TikTok TTS
    TIKTOK_ENDPOINT = 'https://tiktok-tts.weilnet.workers.dev'
    
    # Google Cloud TTS
    GOOGLE_TTS_ENDPOINT = 'https://texttospeech.googleapis.com/v1/text:synthesize'
    GOOGLE_API_KEY = os.environ.get('GOOGLE_TTS_API_KEY')
    
    # Azure Speech Services
    AZURE_ENDPOINT = os.environ.get('AZURE_SPEECH_ENDPOINT')
    AZURE_API_KEY = os.environ.get('AZURE_SPEECH_API_KEY')
    
    # AWS Polly
    AWS_ACCESS_KEY = os.environ.get('AWS_ACCESS_KEY')
    AWS_SECRET_KEY = os.environ.get('AWS_SECRET_KEY')
    AWS_REGION = os.environ.get('AWS_REGION', 'us-east-1')
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    
    # Rate Limiting
    MAX_REQUESTS_PER_MINUTE = 30
    COOLDOWN_SECONDS = 2
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        required = ['API_ID', 'API_HASH', 'BOT_TOKEN']
        missing = [attr for attr in required if not getattr(cls, attr)]
        
        if missing:
            raise ValueError(f"Missing required environment variables: {missing}")
        
        return True
