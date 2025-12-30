import requests
import json
import base64
import os
from typing import Optional, Dict, Any
import asyncio
from google.cloud import texttospeech
import boto3
from azure.cognitiveservices.speech import SpeechConfig, SpeechSynthesizer
from openai import AsyncOpenAI
import pyttsx3

class TTSProvider:
    """Base class for TTS providers"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.name = self.__class__.__name__

    async def generate_audio(self, text: str, voice: str, **kwargs) -> Optional[bytes]:
        """Generate audio from text using the specific provider"""
        raise NotImplementedError

    def get_available_voices(self) -> Dict[str, str]:
        """Get available voices for the provider"""
        raise NotImplementedError

class TikTokTTSProvider(TTSProvider):
    """TikTok TTS Provider"""

    ENDPOINT = 'https://tiktok-tts.weilnet.workers.dev'

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.voices_map = {
            str(i + 1): voice_id for i, voice_id in enumerate([
                "en_us_001", "en_us_006", "en_us_007", "en_us_009", "en_us_010",
                "en_uk_001", "en_uk_003", "en_au_001", "en_au_002", "fr_001",
                "fr_002", "de_001", "de_002", "es_002", "es_mx_002", "es_male_m3",
                "es_female_f6", "es_female_fp1", "es_mx_female_supermom",
                "es_mx_male_transformer", "br_003", "br_004", "br_005", "id_001",
                "jp_001", "jp_003", "jp_005", "jp_006", "kr_002", "kr_004", "kr_003",
                "en_us_ghostface", "en_us_chewbacca", "en_us_c3po", "en_us_stitch",
                "en_us_stormtrooper", "en_us_rocket", "en_female_f08_salut_damour",
                "en_male_m03_lobby", "en_male_m03_sunshine_soon",
                "en_female_f08_warmy_breeze", "en_female_ht_f08_glorious",
                "en_male_sing_funny_it_goes_up", "en_male_m2_xhxs_m03_silly",
                "en_female_ht_f08_wonderful_world"
            ])
        }

        self.voices_list = [
            "1. English US - Female", "2. English US - Male 1", "3. English US - Male 2",
            "4. English US - Male 3", "5. English US - Male 4", "6. English UK - Male 1",
            "7. English UK - Male 2", "8. English AU - Female", "9. English AU - Male",
            "10. French - Male 1", "11. French - Male 2", "12. German - Female",
            "13. German - Male", "14. Spanish - Male", "15. Spanish MX - Male 1",
            "16. Spanish MX - Male 2", "17. Spanish MX - Female 1",
            "18. Spanish MX - Female 2", "19. Spanish MX - Female 3",
            "20. Spanish MX - Optimus Prime (Transformers)", "21. Portuguese BR - Female 2",
            "22. Portuguese BR - Female 3", "23. Portuguese BR - Male", "24. Indonesian - Female",
            "25. Japanese - Female 1", "26. Japanese - Female 2", "27. Japanese - Female 3",
            "28. Japanese - Male", "29. Korean - Male 1", "30. Korean - Male 2",
            "31. Korean - Female", "32. Characters - Ghostface (Scream)",
            "33. Characters - Chewbacca (Star Wars)", "34. Characters - C3PO (Star Wars)",
            "35. Characters - Stitch (Lilo & Stitch)", "36. Characters - Stormtrooper (Star Wars)",
            "37. Characters - Rocket (Guardians of the Galaxy)", "38. Singing - Alto",
            "39. Singing - Tenor", "40. Singing - Sunshine Soon", "41. Singing - Warmy Breeze",
            "42. Singing - Glorious", "43. Singing - It Goes Up", "44. Singing - Chipmunk",
            "45. Singing - Dramatic"
        ]

    async def generate_audio(self, text: str, voice: str, **kwargs) -> Optional[bytes]:
        try:
            voice_id = self.voices_map.get(voice, voice)
            response = requests.post(f"{self.ENDPOINT}/api/generation",
                                   json={"text": text, "voice": voice_id})
            if response.status_code == 200:
                data = response.json()
                if data.get('data'):
                    return base64.b64decode(data['data'])
            return None
        except Exception as e:
            print(f"TikTok TTS error: {e}")
            return None

    def get_available_voices(self) -> Dict[str, str]:
        return self.voices_map

class GoogleTTSProvider(TTSProvider):
    """Google Cloud Text-to-Speech Provider"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = config.get('google_credentials_path', '')
        self.client = texttospeech.TextToSpeechClient()

        self.voices_map = {
            "1": "en-US-Wavenet-F", "2": "en-US-Wavenet-D", "3": "en-GB-Wavenet-A",
            "4": "en-GB-Wavenet-B", "5": "en-AU-Wavenet-A", "6": "en-AU-Wavenet-B",
            "7": "fr-FR-Wavenet-A", "8": "fr-FR-Wavenet-B", "9": "de-DE-Wavenet-A",
            "10": "de-DE-Wavenet-B", "11": "es-ES-Wavenet-A", "12": "es-ES-Wavenet-B",
            "13": "it-IT-Wavenet-A", "14": "pt-BR-Wavenet-A", "15": "ja-JP-Wavenet-A",
            "16": "ko-KR-Wavenet-A", "17": "zh-CN-Wavenet-A", "18": "ru-RU-Wavenet-A"
        }

        self.voices_list = [
            "1. English US - Female (Wavenet)", "2. English US - Male (Wavenet)",
            "3. English UK - Female (Wavenet)", "4. English UK - Male (Wavenet)",
            "5. English AU - Female (Wavenet)", "6. English AU - Male (Wavenet)",
            "7. French - Female (Wavenet)", "8. French - Male (Wavenet)",
            "9. German - Female (Wavenet)", "10. German - Male (Wavenet)",
            "11. Spanish - Female (Wavenet)", "12. Spanish - Male (Wavenet)",
            "13. Italian - Female (Wavenet)", "14. Portuguese BR - Female (Wavenet)",
            "15. Japanese - Female (Wavenet)", "16. Korean - Female (Wavenet)",
            "17. Chinese - Female (Wavenet)", "18. Russian - Female (Wavenet)"
        ]

    async def generate_audio(self, text: str, voice: str, **kwargs) -> Optional[bytes]:
        try:
            voice_id = self.voices_map.get(voice, voice)
            synthesis_input = texttospeech.SynthesisInput(text=text)

            voice_params = texttospeech.VoiceSelectionParams(
                language_code=voice_id[:5],
                name=voice_id
            )

            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=kwargs.get('speed', 1.0),
                pitch=kwargs.get('pitch', 0)
            )

            response = self.client.synthesize_speech(
                input=synthesis_input, voice=voice_params, audio_config=audio_config
            )

            return response.audio_content
        except Exception as e:
            print(f"Google TTS error: {e}")
            return None

    def get_available_voices(self) -> Dict[str, str]:
        return self.voices_map

class OpenAITTSProvider(TTSProvider):
    """OpenAI TTS Provider"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.client = AsyncOpenAI(api_key=config.get('openai_api_key'))

        self.voices_map = {
            "1": "alloy", "2": "echo", "3": "fable", "4": "onyx", "5": "nova", "6": "shimmer"
        }

        self.voices_list = [
            "1. Alloy", "2. Echo", "3. Fable", "4. Onyx", "5. Nova", "6. Shimmer"
        ]

    async def generate_audio(self, text: str, voice: str, **kwargs) -> Optional[bytes]:
        try:
            voice_id = self.voices_map.get(voice, voice)
            response = await self.client.audio.speech.create(
                model="tts-1",
                voice=voice_id,
                input=text,
                response_format="mp3",
                speed=kwargs.get('speed', 1.0)
            )
            return response.content
        except Exception as e:
            print(f"OpenAI TTS error: {e}")
            return None

    def get_available_voices(self) -> Dict[str, str]:
        return self.voices_map

class LocalTTSProvider(TTSProvider):
    """Local TTS Provider using pyttsx3"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.engine = pyttsx3.init()
        voices = self.engine.getProperty('voices')

        self.voices_map = {}
        self.voices_list = []

        for i, voice in enumerate(voices[:10]):  # Limit to first 10 voices
            self.voices_map[str(i + 1)] = voice.id
            self.voices_list.append(f"{i + 1}. {voice.name} ({voice.lang})")

    async def generate_audio(self, text: str, voice: str, **kwargs) -> Optional[bytes]:
        try:
            import tempfile
            voice_id = self.voices_map.get(voice, voice)

            self.engine.setProperty('voice', voice_id)
            if 'speed' in kwargs:
                self.engine.setProperty('rate', 200 * kwargs['speed'])

            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as temp_file:
                self.engine.save_to_file(text, temp_file.name)
                self.engine.runAndWait()

                with open(temp_file.name, 'rb') as f:
                    return f.read()
        except Exception as e:
            print(f"Local TTS error: {e}")
            return None

    def get_available_voices(self) -> Dict[str, str]:
        return self.voices_map

class TTSManager:
    """Manager for multiple TTS providers"""

    def __init__(self, config: Dict[str, Any]):
        self.providers = {}
        self.current_provider = None
        self.config = config

        # Initialize providers
        self._initialize_providers()

    def _initialize_providers(self):
        """Initialize all available TTS providers"""

        # Always include TikTok TTS (free)
        self.providers['tiktok'] = TikTokTTSProvider(self.config)

        # Include Google TTS if credentials provided
        if self.config.get('google_credentials_path'):
            try:
                self.providers['google'] = GoogleTTSProvider(self.config)
            except Exception as e:
                print(f"Failed to initialize Google TTS: {e}")

        # Include OpenAI TTS if API key provided
        if self.config.get('openai_api_key'):
            self.providers['openai'] = OpenAITTSProvider(self.config)

        # Always include local TTS
        self.providers['local'] = LocalTTSProvider(self.config)

        # Set default provider
        self.current_provider = self.providers.get(
            self.config.get('default_provider', 'tiktok'),
            self.providers['tiktok']
        )

    def set_provider(self, provider_name: str) -> bool:
        """Set the active TTS provider"""
        if provider_name in self.providers:
            self.current_provider = self.providers[provider_name]
            return True
        return False

    def get_provider(self) -> TTSProvider:
        """Get the current TTS provider"""
        return self.current_provider

    def get_available_providers(self) -> list:
        """Get list of available providers"""
        return list(self.providers.keys())

    async def generate_audio(self, text: str, voice: str, **kwargs) -> Optional[bytes]:
        """Generate audio using the current provider"""
        if not self.current_provider:
            return None

        return await self.current_provider.generate_audio(text, voice, **kwargs)

    def get_current_voices(self) -> Dict[str, str]:
        """Get voices from the current provider"""
        if not self.current_provider:
            return {}
        return self.current_provider.get_available_voices()

    def get_current_voices_list(self) -> list:
        """Get voices list from the current provider"""
        if not self.current_provider:
            return []
        return getattr(self.current_provider, 'voices_list', [])

# Legacy functions for backward compatibility
def check_service_availability():
    """Check if TikTok TTS service is available"""
    try:
        response = requests.get("https://tiktok-tts.weilnet.workers.dev/api/status")
        data = response.json()
        return response.status_code == 200 and data.get('data') and data['data'].get('available')
    except Exception as e:
        print(f"Error querying API status: {e}")
        return False

# Legacy variables for backward compatibility
voices_list = [
    "1. English US - Female", "2. English US - Male 1", "3. English US - Male 2",
    "4. English US - Male 3", "5. English US - Male 4", "6. English UK - Male 1",
    "7. English UK - Male 2", "8. English AU - Female", "9. English AU - Male",
    "10. French - Male 1", "11. French - Male 2", "12. German - Female",
    "13. German - Male", "14. Spanish - Male", "15. Spanish MX - Male 1",
    "16. Spanish MX - Male 2", "17. Spanish MX - Female 1",
    "18. Spanish MX - Female 2", "19. Spanish MX - Female 3",
    "20. Spanish MX - Optimus Prime (Transformers)", "21. Portuguese BR - Female 2",
    "22. Portuguese BR - Female 3", "23. Portuguese BR - Male", "24. Indonesian - Female",
    "25. Japanese - Female 1", "26. Japanese - Female 2", "27. Japanese - Female 3",
    "28. Japanese - Male", "29. Korean - Male 1", "30. Korean - Male 2",
    "31. Korean - Female", "32. Characters - Ghostface (Scream)",
    "33. Characters - Chewbacca (Star Wars)", "34. Characters - C3PO (Star Wars)",
    "35. Characters - Stitch (Lilo & Stitch)", "36. Characters - Stormtrooper (Star Wars)",
    "37. Characters - Rocket (Guardians of the Galaxy)", "38. Singing - Alto",
    "39. Singing - Tenor", "40. Singing - Sunshine Soon", "41. Singing - Warmy Breeze",
    "42. Singing - Glorious", "43. Singing - It Goes Up", "44. Singing - Chipmunk",
    "45. Singing - Dramatic"
]

voices_map = {
    str(i + 1): voice_id for i, voice_id in enumerate([
        "en_us_001", "en_us_006", "en_us_007", "en_us_009", "en_us_010",
        "en_uk_001", "en_uk_003", "en_au_001", "en_au_002", "fr_001",
        "fr_002", "de_001", "de_002", "es_002", "es_mx_002", "es_male_m3",
        "es_female_f6", "es_female_fp1", "es_mx_female_supermom",
        "es_mx_male_transformer", "br_003", "br_004", "br_005", "id_001",
        "jp_001", "jp_003", "jp_005", "jp_006", "kr_002", "kr_004", "kr_003",
        "en_us_ghostface", "en_us_chewbacca", "en_us_c3po", "en_us_stitch",
        "en_us_stormtrooper", "en_us_rocket", "en_female_f08_salut_damour",
        "en_male_m03_lobby", "en_male_m03_sunshine_soon",
        "en_female_f08_warmy_breeze", "en_female_ht_f08_glorious",
        "en_male_sing_funny_it_goes_up", "en_male_m2_xhxs_m03_silly",
        "en_female_ht_f08_wonderful_world"
    ])
}

def generate_audio(text: str, voice: str) -> Optional[bytes]:
    """Legacy function for backward compatibility"""
    try:
        response = requests.post("https://tiktok-tts.weilnet.workers.dev/api/generation",
                               json={"text": text, "voice": voices_map.get(voice, voice)})
        if response.status_code == 200:
            data = response.json()
            if data.get('data'):
                return base64.b64decode(data['data'])
        return None
    except Exception as e:
        print(f"Error generating audio: {e}")
        return None