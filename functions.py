import requests
import json
import base64
import os
from typing import Optional, Dict, Any

# TTS Providers
TIKTOK_ENDPOINT = 'https://tiktok-tts.weilnet.workers.dev'
GOOGLE_TTS_ENDPOINT = 'https://texttospeech.googleapis.com/v1'
AZURE_TTS_ENDPOINT = 'https://{region}.tts.speech.microsoft.com/cognitiveservices/v1'

# Provider configurations
PROVIDERS = {
    'tiktok': {
        'name': 'TikTok TTS',
        'available': True,
        'endpoint': TIKTOK_ENDPOINT
    },
    'google': {
        'name': 'Google Cloud TTS',
        'available': bool(os.getenv('GOOGLE_APPLICATION_CREDENTIALS')),
        'endpoint': GOOGLE_TTS_ENDPOINT
    },
    'azure': {
        'name': 'Azure Speech Services',
        'available': bool(os.getenv('AZURE_SPEECH_KEY')),
        'endpoint': AZURE_TTS_ENDPOINT
    }
}

# Default provider
DEFAULT_PROVIDER = 'tiktok'

voices_list = [
    "1. English US - Female",
    "2. English US - Male 1",
    "3. English US - Male 2",
    "4. English US - Male 3",
    "5. English US - Male 4",
    "6. English UK - Male 1",
    "7. English UK - Male 2",
    "8. English AU - Female",
    "9. English AU - Male",
    "10. French - Male 1",
    "11. French - Male 2",
    "12. German - Female",
    "13. German - Male",
    "14. Spanish - Male",
    "15. Spanish MX - Male 1",
    "16. Spanish MX - Male 2",
    "17. Spanish MX - Female 1",
    "18. Spanish MX - Female 2",
    "19. Spanish MX - Female 3",
    "20. Spanish MX - Optimus Prime (Transformers)",
    "21. Portuguese BR - Female 2",
    "22. Portuguese BR - Female 3",
    "23. Portuguese BR - Male",
    "24. Indonesian - Female",
    "25. Japanese - Female 1",
    "26. Japanese - Female 2",
    "27. Japanese - Female 3",
    "28. Japanese - Male",
    "29. Korean - Male 1",
    "30. Korean - Male 2",
    "31. Korean - Female",
    "32. Characters - Ghostface (Scream)",
    "33. Characters - Chewbacca (Star Wars)",
    "34. Characters - C3PO (Star Wars)",
    "35. Characters - Stitch (Lilo & Stitch)",
    "36. Characters - Stormtrooper (Star Wars)",
    "37. Characters - Rocket (Guardians of the Galaxy)",
    "38. Singing - Alto",
    "39. Singing - Tenor",
    "40. Singing - Sunshine Soon",
    "41. Singing - Warmy Breeze",
    "42. Singing - Glorious",
    "43. Singing - It Goes Up",
    "44. Singing - Chipmunk",
    "45. Singing - Dramatic"
]

# Google TTS Voice Mappings
google_voices = {
    "en-US-Wavenet-D": "English US - Female (Google)",
    "en-US-Wavenet-A": "English US - Male (Google)",
    "en-GB-Wavenet-A": "English UK - Male (Google)",
    "en-GB-Wavenet-C": "English UK - Female (Google)",
    "fr-FR-Wavenet-A": "French - Male (Google)",
    "fr-FR-Wavenet-C": "French - Female (Google)",
    "de-DE-Wavenet-A": "German - Male (Google)",
    "de-DE-Wavenet-C": "German - Female (Google)",
    "es-ES-Wavenet-A": "Spanish - Male (Google)",
    "es-ES-Wavenet-C": "Spanish - Female (Google)",
    "it-IT-Wavenet-A": "Italian - Male (Google)",
    "pt-BR-Wavenet-A": "Portuguese BR - Female (Google)",
    "ja-JP-Wavenet-A": "Japanese - Male (Google)",
    "ko-KR-Wavenet-A": "Korean - Male (Google)",
}

# Azure Speech Voice Mappings
azure_voices = {
    "en-US-AriaNeural": "English US - Female (Azure)",
    "en-US-GuyNeural": "English US - Male (Azure)",
    "en-GB-RyanNeural": "English UK - Male (Azure)",
    "en-GB-LibbyNeural": "English UK - Female (Azure)",
    "fr-FR-DeniseNeural": "French - Female (Azure)",
    "fr-FR-HenriNeural": "French - Male (Azure)",
    "de-DE-KatjaNeural": "German - Female (Azure)",
    "de-DE-ConradNeural": "German - Male (Azure)",
    "es-ES-ElviraNeural": "Spanish - Female (Azure)",
    "es-ES-AlvaroNeural": "Spanish - Male (Azure)",
    "it-IT-ElsaNeural": "Italian - Female (Azure)",
    "pt-BR-FernandaNeural": "Portuguese BR - Female (Azure)",
    "ja-JP-NanamiNeural": "Japanese - Female (Azure)",
    "ko-KR-SunHiNeural": "Korean - Female (Azure)",
}

# Combine all voice mappings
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

# Add Google voices after TikTok voices
google_start_index = len(voices_map) + 1
for i, (voice_id, voice_label) in enumerate(google_voices.items()):
    voices_map[str(google_start_index + i)] = f"google:{voice_id}"

# Add Azure voices after Google voices
azure_start_index = len(voices_map) + 1
for i, (voice_id, voice_label) in enumerate(azure_voices.items()):
    voices_map[str(azure_start_index + i)] = f"azure:{voice_id}"

# Update voices_list to include all options
tiktok_count = len(voices_list)

# Add Google voices with proper numbering
for i, (voice_id, voice_label) in enumerate(google_voices.items()):
    voices_list.append(f"{tiktok_count + i + 1}. {voice_label}")
    voices_map[str(tiktok_count + i + 1)] = f"google:{voice_id}"

# Add Azure voices with proper numbering
azure_start = len(voices_list)
for i, (voice_id, voice_label) in enumerate(azure_voices.items()):
    voices_list.append(f"{azure_start + i + 1}. {voice_label}")
    voices_map[str(azure_start + i + 1)] = f"azure:{voice_id}"

def check_service_availability():
    """Check availability of all TTS providers"""
    available_providers = []

    # Check TikTok TTS
    try:
        response = requests.get(f"{TIKTOK_ENDPOINT}/api/status")
        data = response.json()
        if response.status_code == 200 and data.get('data') and data['data'].get('available'):
            available_providers.append('tiktok')
    except requests.exceptions.RequestException as e:
        print(f"Error querying TikTok TTS API status: {e}")

    # Check Google TTS
    if os.getenv('GOOGLE_APPLICATION_CREDENTIALS'):
        available_providers.append('google')
        print("Google Cloud TTS is configured")

    # Check Azure TTS
    if os.getenv('AZURE_SPEECH_KEY') and os.getenv('AZURE_SPEECH_REGION'):
        available_providers.append('azure')
        print("Azure Speech Services is configured")

    if not available_providers:
        print("No TTS providers available!")
        return False

    print(f"Available TTS providers: {', '.join(available_providers)}")
    return True

def generate_audio(text: str, voice: str, provider: str = None, speed: float = 1.0, pitch: float = 0.0) -> Optional[bytes]:
    """Generate audio using the specified provider or fallback to available providers"""

    if provider is None:
        provider = DEFAULT_PROVIDER

    # Parse voice if it includes provider prefix
    if ':' in voice:
        provider, voice = voice.split(':', 1)

    # Try the requested provider first
    if provider == 'tiktok':
        audio = generate_tiktok_audio(text, voice)
    elif provider == 'google':
        audio = generate_google_audio(text, voice, speed, pitch)
    elif provider == 'azure':
        audio = generate_azure_audio(text, voice, speed, pitch)
    else:
        print(f"Unknown provider: {provider}")
        audio = None

    # Fallback to other providers if the requested one fails
    if audio is None and provider != 'tiktok':
        print(f"Failed to generate with {provider}, falling back to TikTok TTS")
        audio = generate_tiktok_audio(text, voice.split(':')[-1] if ':' in voice else voice)

    return audio

def generate_tiktok_audio(text: str, voice: str) -> Optional[bytes]:
    """Generate audio using TikTok TTS API"""
    try:
        response = requests.post(f"{TIKTOK_ENDPOINT}/api/generation", json={"text": text, "voice": voice})
        if response.status_code == 200:
            data = response.json()
            if data.get('data'):
                return base64.b64decode(data['data'])
            else:
                print(f"TikTok TTS generation failed: {data.get('error', 'Unknown error')}")
                return None
        else:
            print(f"Failed to generate TikTok TTS audio: {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Error generating TikTok TTS audio: {e}")
        return None

def generate_google_audio(text: str, voice: str, speed: float = 1.0, pitch: float = 0.0) -> Optional[bytes]:
    """Generate audio using Google Cloud TTS"""
    try:
        from google.cloud import texttospeech

        client = texttospeech.TextToSpeechClient()
        synthesis_input = texttospeech.SynthesisInput(text=text)

        voice_params = texttospeech.VoiceSelectionParams(
            language_code=voice.split('-')[0] + '-' + voice.split('-')[1],
            name=voice
        )

        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=speed,
            pitch=pitch
        )

        response = client.synthesize_speech(
            input=synthesis_input,
            voice=voice_params,
            audio_config=audio_config
        )

        return response.audio_content
    except ImportError:
        print("Google Cloud TTS libraries not installed. Install with: pip install google-cloud-texttospeech")
        return None
    except Exception as e:
        print(f"Error generating Google TTS audio: {e}")
        return None

def generate_azure_audio(text: str, voice: str, speed: float = 1.0, pitch: float = 0.0) -> Optional[bytes]:
    """Generate audio using Azure Speech Services"""
    try:
        region = os.getenv('AZURE_SPEECH_REGION', 'eastus')
        key = os.getenv('AZURE_SPEECH_KEY')

        if not key:
            print("Azure Speech Services key not found in environment variables")
            return None

        headers = {
            'Ocp-Apim-Subscription-Key': key,
            'Content-Type': 'application/ssml+xml',
            'X-Microsoft-OutputFormat': 'audio-16khz-128kbitrate-mono-mp3'
        }

        # Create SSML with prosody controls
        ssml = f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="{voice[:5]}">'
        ssml += f'<voice name="{voice}">'
        if speed != 1.0 or pitch != 0.0:
            ssml += f'<prosody rate="{speed}" pitch="{pitch:+.1f}st">{text}</prosody>'
        else:
            ssml += text
        ssml += '</voice></speak>'

        response = requests.post(
            f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1",
            headers=headers,
            data=ssml.encode('utf-8')
        )

        if response.status_code == 200:
            return response.content
        else:
            print(f"Azure TTS error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"Error generating Azure TTS audio: {e}")
        return None

def preview_voice(voice_id: str) -> Optional[bytes]:
    """Generate a preview audio for the selected voice"""
    preview_text = "Hello, this is a preview of my voice."
    return generate_audio(preview_text, voice_id)
