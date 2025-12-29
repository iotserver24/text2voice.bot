import requests
import json
import base64
import logging
from typing import Optional, Dict, List
from config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Extended voice list with more options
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
    "20. Spanish MX - Optimus Prime",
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
    "32. Characters - Ghostface",
    "33. Characters - Chewbacca",
    "34. Characters - C3PO",
    "35. Characters - Stitch",
    "36. Characters - Stormtrooper",
    "37. Characters - Rocket",
    "38. Singing - Alto",
    "39. Singing - Tenor",
    "40. Singing - Sunshine Soon",
    "41. Singing - Warmy Breeze",
    "42. Singing - Glorious",
    "43. Singing - It Goes Up",
    "44. Singing - Chipmunk",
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

def check_service_availability() -> bool:
    """Check if TikTok TTS service is available"""
    try:
        response = requests.get(f"{Config.ENDPOINT}/api/status", timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get('data', {}).get('available', False)
        return False
    except requests.exceptions.RequestException as e:
        logger.error(f"Error checking service availability: {e}")
        return False

def generate_audio(text: str, voice: str) -> Optional[bytes]:
    """Generate audio using TikTok TTS service"""
    try:
        # Validate inputs
        if not text or not text.strip():
            logger.error("Empty text provided")
            return None
        
        if not voice or voice not in voices_map:
            logger.error(f"Invalid voice: {voice}")
            return None
        
        # Make request to TikTok TTS API
        response = requests.post(
            f"{Config.ENDPOINT}/api/generation",
            json={"text": text, "voice": voices_map[voice]},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('data'):
                # Decode base64-encoded audio data
                return base64.b64decode(data['data'])
            else:
                error_msg = data.get('error', 'Unknown error')
                logger.error(f"TTS generation failed: {error_msg}")
                return None
        else:
            logger.error(f"TTS API error: {response.status_code} - {response.text}")
            return None
            
    except requests.exceptions.Timeout:
        logger.error("Request timeout while generating audio")
        return None
    except requests.exceptions.RequestException as e:
        logger.error(f"Request error while generating audio: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error generating audio: {e}")
        return None

def get_voice_info(voice_id: str) -> Optional[Dict]:
    """Get information about a specific voice"""
    try:
        index = int(voice_id) - 1
        if 0 <= index < len(voices_list):
            return {
                "id": voice_id,
                "name": voices_list[index],
                "voice_code": voices_map[voice_id]
            }
        return None
    except (ValueError, IndexError):
        return None

def get_voices_by_language(language: str) -> List[str]:
    """Get voices filtered by language"""
    language_voices = []
    for i, voice_name in enumerate(voices_list, 1):
        if language.lower() in voice_name.lower():
            language_voices.append(str(i))
    return language_voices

def validate_text_length(text: str) -> bool:
    """Validate if text is within acceptable length limits"""
    if not text:
        return False
    
    # Check byte length (TikTok TTS has limits)
    byte_length = len(text.encode('utf-8'))
    return byte_length <= Config.TEXT_BYTE_LIMIT

def split_text_if_needed(text: str) -> List[str]:
    """Split text into chunks if it exceeds the limit"""
    if validate_text_length(text):
        return [text]
    
    # Split text into sentences
    sentences = text.split('. ')
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        test_chunk = current_chunk + (". " if current_chunk else "") + sentence
        if validate_text_length(test_chunk):
            current_chunk = test_chunk
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = sentence
    
    if current_chunk:
        chunks.append(current_chunk)
    
    return chunks
