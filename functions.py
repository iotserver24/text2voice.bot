import requests
import os
import json
from typing import Dict, List, Optional, Tuple
import logging
import base64

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# TikTok TTS Configuration
TIKTOK_ENDPOINT = 'https://tiktok-tts.weilnet.workers.dev'

# Google Cloud TTS Configuration
GOOGLE_TTS_ENDPOINT = 'https://texttospeech.googleapis.com/v1/text:synthesize'
GOOGLE_API_KEY = os.environ.get('GOOGLE_TTS_API_KEY')

# Azure Speech Configuration
AZURE_ENDPOINT = os.environ.get('AZURE_SPEECH_ENDPOINT')
AZURE_API_KEY = os.environ.get('AZURE_SPEECH_API_KEY')

# Amazon Polly Configuration
AWS_ACCESS_KEY = os.environ.get('AWS_ACCESS_KEY')
AWS_SECRET_KEY = os.environ.get('AWS_SECRET_KEY')
AWS_REGION = os.environ.get('AWS_REGION', 'us-east-1')

# Voice configurations
voices_list = [
    "1. English US - Female (TikTok)",
    "2. English US - Male 1 (TikTok)",
    "3. English US - Male 2 (TikTok)",
    "4. English US - Male 3 (TikTok)",
    "5. English US - Male 4 (TikTok)",
    "6. English UK - Male 1 (TikTok)",
    "7. English UK - Male 2 (TikTok)",
    "8. English AU - Female (TikTok)",
    "9. English AU - Male (TikTok)",
    "10. French - Female (TikTok)",
    "11. French - Male (TikTok)",
    "12. German - Female (TikTok)",
    "13. German - Male (TikTok)",
    "14. Spanish - Female (TikTok)",
    "15. Spanish MX - Female (TikTok)",
    "16. Spanish - Male (TikTok)",
    "17. Spanish MX - Female (TikTok)",
    "18. Spanish MX - Male (TikTok)",
    "19. Portuguese - Female (TikTok)",
    "20. Portuguese - Male 1 (TikTok)",
    "21. Portuguese - Male 2 (TikTok)",
    "22. Indonesian - Female (TikTok)",
    "23. Japanese - Female (TikTok)",
    "24. Japanese - Male 1 (TikTok)",
    "25. Japanese - Male 2 (TikTok)",
    "26. Korean - Female (TikTok)",
    "27. Korean - Male 1 (TikTok)",
    "28. Korean - Male 2 (TikTok)",
    "29. English US - Ghostface (TikTok)",
    "30. English US - Chewbacca (TikTok)",
    "31. English US - C3PO (TikTok)",
    "32. English US - Stitch (TikTok)",
    "33. English US - Stormtrooper (TikTok)",
    "34. English US - Rocket (TikTok)",
    "35. English US - Female (Google)",
    "36. English US - Male (Google)",
    "37. English UK - Female (Google)",
    "38. English UK - Male (Google)",
    "39. Spanish - Female (Google)",
    "40. French - Female (Google)",
    "41. German - Female (Google)",
    "42. Italian - Female (Google)",
    "43. Portuguese - Female (Google)",
    "44. Russian - Female (Google)",
    "45. Chinese - Female (Google)",
    "46. Japanese - Female (Google)",
    "47. Korean - Female (Google)",
    "48. Arabic - Female (Google)",
    "49. Hindi - Female (Google)",
    "50. English US - Female (Azure)",
    "51. English US - Male (Azure)",
    "52. English UK - Female (Azure)",
    "53. English UK - Male (Azure)",
    "54. Spanish - Female (Azure)",
    "55. French - Female (Azure)",
    "56. German - Female (Azure)",
    "57. Italian - Female (Azure)",
    "58. Portuguese - Female (Azure)",
    "59. Russian - Female (Azure)",
    "60. Chinese - Female (Azure)",
    "61. Japanese - Female (Azure)",
    "62. Korean - Female (Azure)",
    "63. Arabic - Female (Azure)",
    "64. Hindi - Female (Azure)",
    "65. English US - Female (AWS)",
    "66. English US - Male (AWS)",
    "67. English UK - Female (AWS)",
    "68. English UK - Male (AWS)",
    "69. Spanish - Female (AWS)",
    "70. French - Female (AWS)",
    "71. German - Female (AWS)",
    "72. Italian - Female (AWS)",
    "73. Portuguese - Female (AWS)",
    "74. Russian - Female (AWS)",
    "75. Chinese - Female (AWS)",
    "76. Japanese - Female (AWS)",
    "77. Korean - Female (AWS)",
    "78. Arabic - Female (AWS)",
    "79. Hindi - Female (AWS)"
]

voices_map = {
    str(i + 1): voice_id for i, voice_id in enumerate([
        # TikTok voices (1-34)
        "en_us_001", "en_us_006", "en_us_007", "en_us_009", "en_us_010",
        "en_uk_001", "en_uk_003", "en_au_001", "en_au_002", "fr_001",
        "fr_002", "de_001", "de_002", "es_002", "es_mx_002", "es_male_m3",
        "es_female_f6", "es_female_fp1", "es_mx_female_supermom",
        "es_mx_male_transformer", "br_003", "br_004", "br_005", "id_001",
        "jp_001", "jp_003", "jp_005", "jp_006", "kr_002", "kr_004", "kr_003",
        "en_us_ghostface", "en_us_chewbacca", "en_us_c3po", "en_us_stitch",
        "en_us_stormtrooper", "en_us_rocket",
        # Google voices (35-49)
        "en-US-Wavenet-F", "en-US-Wavenet-D", "en-GB-Wavenet-A", "en-GB-Wavenet-B",
        "es-ES-Wavenet-D", "fr-FR-Wavenet-A", "de-DE-Wavenet-D", "it-IT-Wavenet-A",
        "pt-BR-Wavenet-A", "ru-RU-Wavenet-D", "cmn-CN-Wavenet-A", "ja-JP-Wavenet-D",
        "ko-KR-Wavenet-D", "ar-XA-Wavenet-A", "hi-IN-Wavenet-D",
        # Azure voices (50-64)
        "en-US-JennyNeural", "en-US-GuyNeural", "en-GB-LibbyNeural", "en-GB-RyanNeural",
        "es-ES-ElviraNeural", "fr-FR-DeniseNeural", "de-DE-KatjaNeural", "it-IT-ElsaNeural",
        "pt-BR-FernandaNeural", "ru-RU-SvetlanaNeural", "zh-CN-XiaoxiaoNeural", "ja-JP-NanamiNeural",
        "ko-KR-SunHiNeural", "ar-SA-ZariyahNeural", "hi-IN-SwaraNeural",
        # AWS voices (65-79)
        "Joanna", "Matthew", "Emma", "Brian", "Lucia", "Celine", "Marlene", "Bianca",
        "Camila", "Tatyana", "Zhiyu", "Mizuki", "Seoyeon", "Zeina", "Aditi"
    ])
}

# Provider mapping
provider_map = {
    **{str(i + 1): "tiktok" for i in range(34)},
    **{str(i + 35): "google" for i in range(15)},
    **{str(i + 50): "azure" for i in range(15)},
    **{str(i + 65): "aws" for i in range(15)}
}

def check_service_availability() -> Dict[str, bool]:
    """Check availability of all TTS services"""
    services = {
        "tiktok": False,
        "google": False,
        "azure": False,
        "aws": False
    }
    
    # Check TikTok TTS
    try:
        response = requests.get(f"{TIKTOK_ENDPOINT}/api/status", timeout=5)
        if response.status_code == 200:
            data = response.json()
            services["tiktok"] = data.get('data', {}).get('available', False)
    except Exception as e:
        logger.error(f"TikTok TTS check failed: {e}")
    
    # Check Google TTS
    if GOOGLE_API_KEY:
        try:
            test_payload = {
                "input": {"text": "test"},
                "voice": {"languageCode": "en-US"},
                "audioConfig": {"audioEncoding": "MP3"}
            }
            response = requests.post(
                f"{GOOGLE_TTS_ENDPOINT}?key={GOOGLE_API_KEY}",
                json=test_payload,
                timeout=5
            )
            services["google"] = response.status_code == 200
        except Exception as e:
            logger.error(f"Google TTS check failed: {e}")
    
    # Check Azure Speech
    if AZURE_ENDPOINT and AZURE_API_KEY:
        try:
            headers = {
                "Ocp-Apim-Subscription-Key": AZURE_API_KEY,
                "Content-Type": "application/ssml+xml"
            }
            ssml = "<speak version='1.0' xml:lang='en-US'><voice name='en-US-JennyNeural'>test</voice></speak>"
            response = requests.post(
                f"{AZURE_ENDPOINT}/cognitiveservices/v1",
                headers=headers,
                data=ssml,
                timeout=5
            )
            services["azure"] = response.status_code == 200
        except Exception as e:
            logger.error(f"Azure Speech check failed: {e}")
    
    # Check AWS Polly
    if AWS_ACCESS_KEY and AWS_SECRET_KEY:
        try:
            import boto3
            polly = boto3.client(
                'polly',
                aws_access_key_id=AWS_ACCESS_KEY,
                aws_secret_access_key=AWS_SECRET_KEY,
                region_name=AWS_REGION
            )
            response = polly.describe_voices()
            services["aws"] = "Voices" in response
        except Exception as e:
            logger.error(f"AWS Polly check failed: {e}")
    
    return services

def generate_tiktok_audio(text: str, voice: str) -> Optional[bytes]:
    """Generate audio using TikTok TTS"""
    try:
        response = requests.post(
            f"{TIKTOK_ENDPOINT}/api/generation",
            json={"text": text, "voice": voice},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('data'):
                return base64.b64decode(data['data'])
        else:
            logger.error(f"TikTok TTS error: {response.status_code}")
        return None
    except Exception as e:
        logger.error(f"TikTok TTS generation failed: {e}")
        return None

def generate_google_audio(text: str, voice: str, speed: float = 1.0, pitch: float = 0.0) -> Optional[bytes]:
    """Generate audio using Google Cloud TTS"""
    if not GOOGLE_API_KEY:
        logger.error("Google TTS API key not configured")
        return None
    
    try:
        payload = {
            "input": {"text": text},
            "voice": {"name": voice, "languageCode": voice[:5]},
            "audioConfig": {
                "audioEncoding": "MP3",
                "speakingRate": speed,
                "pitch": pitch
            }
        }
        
        response = requests.post(
            f"{GOOGLE_TTS_ENDPOINT}?key={GOOGLE_API_KEY}",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return base64.b64decode(result["audioContent"])
        else:
            logger.error(f"Google TTS error: {response.status_code}")
        return None
    except Exception as e:
        logger.error(f"Google TTS generation failed: {e}")
        return None

def generate_azure_audio(text: str, voice: str, speed: float = 1.0, pitch: str = "default") -> Optional[bytes]:
    """Generate audio using Azure Speech Services"""
    if not AZURE_ENDPOINT or not AZURE_API_KEY:
        logger.error("Azure Speech credentials not configured")
        return None
    
    try:
        ssml = f"""
        <speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">
            <voice name="{voice}">
                <prosody rate="{speed}" pitch="{pitch}">
                    {text}
                </prosody>
            </voice>
        </speak>
        """
        
        headers = {
            "Ocp-Apim-Subscription-Key": AZURE_API_KEY,
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "audio-16khz-128kbitrate-mono-mp3"
        }
        
        response = requests.post(
            f"{AZURE_ENDPOINT}/cognitiveservices/v1",
            headers=headers,
            data=ssml.strip(),
            timeout=30
        )
        
        if response.status_code == 200:
            return response.content
        else:
            logger.error(f"Azure Speech error: {response.status_code}")
        return None
    except Exception as e:
        logger.error(f"Azure Speech generation failed: {e}")
        return None

def generate_aws_audio(text: str, voice: str, speed: str = "medium", engine: str = "neural") -> Optional[bytes]:
    """Generate audio using Amazon Polly"""
    if not AWS_ACCESS_KEY or not AWS_SECRET_KEY:
        logger.error("AWS credentials not configured")
        return None
    
    try:
        import boto3
        
        polly = boto3.client(
            'polly',
            aws_access_key_id=AWS_ACCESS_KEY,
            aws_secret_access_key=AWS_SECRET_KEY,
            region_name=AWS_REGION
        )
        
        response = polly.synthesize_speech(
            Text=text,
            VoiceId=voice,
            OutputFormat='mp3',
            Engine=engine,
            SpeechRate=speed
        )
        
        return response['AudioStream'].read()
    except Exception as e:
        logger.error(f"AWS Polly generation failed: {e}")
        return None

def generate_audio(text: str, voice: str, provider: str = None, **kwargs) -> Optional[bytes]:
    """Generate audio using the specified provider"""
    if not provider:
        provider = provider_map.get(voice, "tiktok")
    
    if provider == "tiktok":
        return generate_tiktok_audio(text, voice)
    elif provider == "google":
        return generate_google_audio(text, voice, **kwargs)
    elif provider == "azure":
        return generate_azure_audio(text, voice, **kwargs)
    elif provider == "aws":
        return generate_aws_audio(text, voice, **kwargs)
    else:
        logger.error(f"Unknown provider: {provider}")
        return None

def split_text(text: str, max_length: int = 300) -> List[str]:
    """Split text into chunks that don't exceed the maximum length"""
    if len(text.encode('utf-8')) <= max_length:
        return [text]
    
    chunks = []
    current_chunk = ""
    
    for word in text.split():
        test_chunk = current_chunk + (" " if current_chunk else "") + word
        if len(test_chunk.encode('utf-8')) <= max_length:
            current_chunk = test_chunk
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = word
    
    if current_chunk:
        chunks.append(current_chunk)
    
    return chunks

def get_voice_info(voice_id: str) -> Dict:
    """Get information about a specific voice"""
    index = int(voice_id) - 1
    if 0 <= index < len(voices_list):
        return {
            "name": voices_list[index],
            "id": voices_map[voice_id],
            "provider": provider_map[voice_id]
        }
    return {}

def get_available_providers() -> List[str]:
    """Get list of available TTS providers"""
    providers = set(provider_map.values())
    return sorted(list(providers))

def get_voices_by_provider(provider: str) -> List[str]:
    """Get all voices for a specific provider"""
    return [vid for vid, prov in provider_map.items() if prov == provider]
