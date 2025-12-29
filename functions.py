import requests
import os
import json
import base64
from typing import Optional, Dict, List

# TikTok TTS Configuration
TIKTOK_ENDPOINT = 'https://tiktok-tts.weilnet.workers.dev'

# Google Cloud TTS Configuration
GOOGLE_ENABLED = os.getenv('GOOGLE_TTS_ENABLED', 'false').lower() == 'true'
GOOGLE_CREDENTIALS_PATH = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')

# Azure Speech Configuration
AZURE_ENABLED = os.getenv('AZURE_SPEECH_ENABLED', 'false').lower() == 'true'
AZURE_SPEECH_KEY = os.getenv('AZURE_SPEECH_KEY')
AZURE_SPEECH_REGION = os.getenv('AZURE_SPEECH_REGION', 'eastus')

# Initialize clients
google_client = None
azure_config = None

if GOOGLE_ENABLED and GOOGLE_CREDENTIALS_PATH:
    try:
        from google.cloud import texttospeech
        google_client = texttospeech.TextToSpeechClient.from_service_account_file(GOOGLE_CREDENTIALS_PATH)
    except ImportError:
        print("Google Cloud TTS library not installed. Install with: pip install google-cloud-texttospeech")
    except Exception as e:
        print(f"Failed to initialize Google TTS client: {e}")

if AZURE_ENABLED and AZURE_SPEECH_KEY:
    try:
        import azure.cognitiveservices.speech as speechsdk
        azure_config = speechsdk.SpeechConfig(subscription=AZURE_SPEECH_KEY, region=AZURE_SPEECH_REGION)
    except ImportError:
        print("Azure Speech library not installed. Install with: pip install azure-cognitiveservices-speech")
    except Exception as e:
        print(f"Failed to initialize Azure Speech client: {e}")

# Voice configurations
tiktok_voices_list = [
    "1. English US - Female",
    "2. English US - Male 1",
    "3. English US - Male 2",
    "4. English US - Male 3",
    "5. English US - Male 4",
    "6. English UK - Male 1",
    "7. English UK - Male 2",
    "8. English AU - Female",
    "9. English AU - Male",
    "10. French - Female",
    "11. French - Male",
    "12. German - Female",
    "13. German - Male",
    "14. Spanish - Female",
    "15. Spanish MX - Female",
    "16. Spanish - Male",
    "17. Spanish - Female 2",
    "18. Spanish MX - Female 2",
    "19. Spanish MX - Male",
    "20. Portuguese - Female",
    "21. Portuguese - Male 1",
    "22. Portuguese - Male 2",
    "23. Indonesian - Female",
    "24. Japanese - Female 1",
    "25. Japanese - Female 2",
    "26. Japanese - Male",
    "27. Japanese - Male 2",
    "28. Korean - Female 1",
    "29. Korean - Female 2",
    "30. Korean - Male",
    "31. Characters - Ghostface",
    "32. Characters - Chewbacca",
    "33. Characters - C3PO",
    "34. Characters - Stitch",
    "35. Characters - Stormtrooper",
    "36. Characters - Rocket",
    "37. Singing - Alto",
    "38. Singing - Tenor",
    "39. Singing - Sunshine",
    "40. Singing - Warm Breeze",
    "41. Singing - Glorious",
    "42. Singing - Goes Up",
    "43. Singing - Chipmunk",
    "44. Singing - Dramatic",
    "45. English US - Female 2",
    "46. English US - Male 5",
    "47. English UK - Female",
    "48. English AU - Female 2",
    "49. French - Male 2",
    "50. German - Female 2"
]

tiktok_voices_map = {
    str(i + 1): voice_id for i, voice_id in enumerate([
        "en_us_001", "en_us_006", "en_us_007", "en_us_009", "en_us_010",
        "en_uk_001", "en_uk_003", "en_au_001", "en_au_002", "fr_001",
        "fr_002", "de_001", "de_002", "es_002", "es_mx_002", "es_male_m3",
        "es_female_f6", "es_female_fp1", "es_mx_female_supermom",
        "es_mx_male_transformer", "br_003", "br_004", "br_005", "id_001",
        "jp_001", "jp_003", "jp_005", "jp_006", "kr_002", "kr_004", "kr_003",
        "en_us_ghostface", "en_us_chewbacca", "en_us_c3po", "en_us_stitch",
        "en_us_stormtrooper", "en_us_rocket", "en_female_f08_salut_damour",
        "en_male_m2_joyful", "en_male_m3_energetic", "en_female_f08_warmy",
        "en_male_m3_friendly", "en_female_htf_euphoric", "en_female_emotional",
        "en_male_narration", "en_male_calm", "en_female_storytelling",
        "en_us_male_goofy", "en_us_female_dramatic", "en_us_male_cool",
        "en_uk_female_madam", "en_uk_male_mysterious", "en_au_female_gday",
        "en_au_male_mate", "fr_female_chanson", "fr_male_elegant",
        "de_female_happy", "de_male_professional", "es_female_emotional",
        "es_male_romantic", "es_mx_female_traditional", "es_mx_male_modern",
        "br_female_energetic", "br_male_smooth", "id_female_casual",
        "jp_female_cute", "jp_male_formal", "kr_female_bright", "kr_male_gentle"
    ])
}

# Google Cloud TTS voices
google_voices_list = [
    "G1. English US - Female (Standard)",
    "G2. English US - Male (Standard)",
    "G3. English US - Female (WaveNet)",
    "G4. English US - Male (WaveNet)",
    "G5. English UK - Female (Standard)",
    "G6. English UK - Male (Standard)",
    "G7. English UK - Female (WaveNet)",
    "G8. English UK - Male (WaveNet)",
    "G9. Spanish - Female (Standard)",
    "G10. Spanish - Male (Standard)",
    "G11. French - Female (Standard)",
    "G12. French - Male (Standard)",
    "G13. German - Female (Standard)",
    "G14. German - Male (Standard)",
    "G15. Japanese - Female (Standard)",
    "G16. Japanese - Male (Standard)",
    "G17. Korean - Female (Standard)",
    "G18. Korean - Male (Standard)"
]

google_voices_map = {
    "G1": "en-US-Standard-C",
    "G2": "en-US-Standard-B",
    "G3": "en-US-Wavenet-C",
    "G4": "en-US-Wavenet-B",
    "G5": "en-GB-Standard-A",
    "G6": "en-GB-Standard-B",
    "G7": "en-GB-Wavenet-A",
    "G8": "en-GB-Wavenet-B",
    "G9": "es-ES-Standard-A",
    "G10": "es-ES-Standard-B",
    "G11": "fr-FR-Standard-A",
    "G12": "fr-FR-Standard-B",
    "G13": "de-DE-Standard-A",
    "G14": "de-DE-Standard-B",
    "G15": "ja-JP-Standard-A",
    "G16": "ja-JP-Standard-B",
    "G17": "ko-KR-Standard-A",
    "G18": "ko-KR-Standard-B"
}

# Azure Speech voices
azure_voices_list = [
    "A1. English US - Female (Jenny)",
    "A2. English US - Male (Guy)",
    "A3. English UK - Female (Libby)",
    "A4. English UK - Male (Ryan)",
    "A5. Spanish - Female (Elvira)",
    "A6. Spanish - Male (Alvaro)",
    "A7. French - Female (Denise)",
    "A8. French - Male (Henri)",
    "A9. German - Female (Katrin)",
    "A10. German - Male (Conrad)",
    "A11. Japanese - Female (Nanami)",
    "A12. Japanese - Male (Keita)",
    "A13. Korean - Female (SunHi)",
    "A14. Korean - Male (InJoon)"
]

azure_voices_map = {
    "A1": "en-US-JennyNeural",
    "A2": "en-US-GuyNeural",
    "A3": "en-GB-LibbyNeural",
    "A4": "en-GB-RyanNeural",
    "A5": "es-ES-ElviraNeural",
    "A6": "es-ES-AlvaroNeural",
    "A7": "fr-FR-DeniseNeural",
    "A8": "fr-FR-HenriNeural",
    "A9": "de-DE-KatrinNeural",
    "A10": "de-DE-ConradNeural",
    "A11": "ja-JP-NanamiNeural",
    "A12": "ja-JP-KeitaNeural",
    "A13": "ko-KR-SunHiNeural",
    "A14": "ko-KR-InJoonNeural"
}

# Combined voice lists
all_voices_list = []
all_voices_map = {}

if tiktok_voices_list:
    all_voices_list.extend(tiktok_voices_list)
    all_voices_map.update(tiktok_voices_map)

if GOOGLE_ENABLED and google_voices_list:
    all_voices_list.extend(google_voices_list)
    all_voices_map.update(google_voices_map)

if AZURE_ENABLED and azure_voices_list:
    all_voices_list.extend(azure_voices_list)
    all_voices_map.update(azure_voices_map)

def check_service_availability():
    """Check if TTS services are available"""
    services = {}
    
    # Check TikTok TTS
    try:
        response = requests.get(f"{TIKTOK_ENDPOINT}/api/status", timeout=5)
        if response.status_code == 200:
            data = response.json()
            services['tiktok'] = data.get('data', {}).get('available', False)
        else:
            services['tiktok'] = False
    except:
        services['tiktok'] = False
    
    # Check Google TTS
    services['google'] = google_client is not None
    
    # Check Azure Speech
    services['azure'] = azure_config is not None
    
    return services

def generate_tiktok_audio(text: str, voice: str, speed: float = 1.0) -> Optional[bytes]:
    """Generate audio using TikTok TTS"""
    try:
        response = requests.post(f"{TIKTOK_ENDPOINT}/api/generation", 
                               json={"text": text, "voice": voice}, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('data'):
                return base64.b64decode(data['data'])
        return None
    except Exception as e:
        print(f"TikTok TTS error: {e}")
        return None

def generate_google_audio(text: str, voice: str, speed: float = 1.0, pitch: float = 0.0) -> Optional[bytes]:
    """Generate audio using Google Cloud TTS"""
    if not google_client:
        return None
    
    try:
        from google.cloud import texttospeech
        
        synthesis_input = texttospeech.SynthesisInput(text=text)
        
        voice_params = texttospeech.VoiceSelectionParams(
            language_code=voice[:5],  # Extract language code
            name=voice
        )
        
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=speed,
            pitch=pitch
        )
        
        response = google_client.synthesize_speech(
            input=synthesis_input,
            voice=voice_params,
            audio_config=audio_config
        )
        
        return response.audio_content
    except Exception as e:
        print(f"Google TTS error: {e}")
        return None

def generate_azure_audio(text: str, voice: str, speed: float = 1.0, pitch: float = 0.0) -> Optional[bytes]:
    """Generate audio using Azure Speech Services"""
    if not azure_config:
        return None
    
    try:
        import azure.cognitiveservices.speech as speechsdk
        
        # Set voice and speech parameters
        azure_config.speech_synthesis_voice_name = voice
        
        # Create synthesizer
        synthesizer = speechsdk.SpeechSynthesizer(
            speech_config=azure_config,
            audio_config=None
        )
        
        # Build SSML with speed and pitch control
        ssml = f"""
        <speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">
            <voice name="{voice}">
                <prosody rate="{speed}" pitch="{pitch}%">
                    {text}
                </prosody>
            </voice>
        </speak>
        """
        
        result = synthesizer.speak_ssml_async(ssml).get()
        
        if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
            return result.audio_data
        else:
            print(f"Azure Speech error: {result.reason}")
            return None
    except Exception as e:
        print(f"Azure Speech error: {e}")
        return None

def generate_audio(text: str, voice: str, provider: str = "tiktok", speed: float = 1.0, pitch: float = 0.0, format: str = "mp3") -> Optional[bytes]:
    """Generate audio using specified provider"""
    if provider == "tiktok":
        return generate_tiktok_audio(text, voice, speed)
    elif provider == "google":
        return generate_google_audio(text, voice, speed, pitch)
    elif provider == "azure":
        return generate_azure_audio(text, voice, speed, pitch)
    else:
        return None

def get_voice_provider(voice_key: str) -> str:
    """Determine which provider a voice belongs to"""
    if voice_key in tiktok_voices_map:
        return "tiktok"
    elif voice_key in google_voices_map:
        return "google"
    elif voice_key in azure_voices_map:
        return "azure"
    else:
        return "tiktok"  # Default

def preview_voice(voice_key: str, provider: str = None) -> Optional[bytes]:
    """Generate a short preview of the selected voice"""
    if not provider:
        provider = get_voice_provider(voice_key)
    
    preview_text = "Hello, this is a preview of my voice."
    
    if provider == "tiktok":
        voice_id = tiktok_voices_map.get(voice_key)
        if voice_id:
            return generate_tiktok_audio(preview_text, voice_id)
    elif provider == "google":
        voice_id = google_voices_map.get(voice_key)
        if voice_id:
            return generate_google_audio(preview_text, voice_id)
    elif provider == "azure":
        voice_id = azure_voices_map.get(voice_key)
        if voice_id:
            return generate_azure_audio(preview_text, voice_id)
    
    return None
