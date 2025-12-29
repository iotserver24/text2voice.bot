import requests
import json
import base64

ENDPOINT = 'https://tiktok-tts.weilnet.workers.dev'

voices_list = [
    "👩 English US - Female",
    "👨 English US - Male 1",
    "👨 English US - Male 2",
    "👨 English US - Male 3",
    "👨 English US - Male 4",
    "🇬🇧 English UK - Male 1",
    "🇬🇧 English UK - Male 2",
    "🇦🇺 English AU - Female",
    "🇦🇺 English AU - Male",
    "🇫🇷 French - Male 1",
    "🇫🇷 French - Male 2",
    "🇩🇪 German - Female",
    "🇩🇪 German - Male",
    "🇪🇸 Spanish - Male",
    "🇲🇽 Spanish MX - Male 1",
    "🇲🇽 Spanish MX - Male 2",
    "🇲🇽 Spanish MX - Female 1",
    "🇲🇽 Spanish MX - Female 2",
    "🇲🇽 Spanish MX - Female 3",
    "🤖 Spanish MX - Optimus Prime",
    "🇧🇷 Portuguese BR - Female 2",
    "🇧🇷 Portuguese BR - Female 3",
    "🇧🇷 Portuguese BR - Male",
    "🇮🇩 Indonesian - Female",
    "🇯🇵 Japanese - Female 1",
    "🇯🇵 Japanese - Female 2",
    "🇯🇵 Japanese - Female 3",
    "🇯🇵 Japanese - Male",
    "🇰🇷 Korean - Male 1",
    "🇰🇷 Korean - Male 2",
    "🇰🇷 Korean - Female",
    "😱 Ghostface (Scream)",
    "🐻 Chewbacca (Star Wars)",
    "🤖 C3PO (Star Wars)",
    "👽 Stitch (Lilo & Stitch)",
    "⚔️ Stormtrooper (Star Wars)",
    "🚀 Rocket (Guardians)",
    "🎵 Singing - Alto",
    "🎵 Singing - Tenor",
    "🎵 Singing - Sunshine Soon",
    "🎵 Singing - Warmy Breeze",
    "🎵 Singing - Glorious",
    "🎵 Singing - It Goes Up",
    "🎵 Singing - Chipmunk",
    "🎵 Singing - Dramatic"
]

# Voice categories for organized display
voice_categories = {
    "🇺🇸 English US": list(range(0, 5)),
    "🌍 English (UK/AU)": list(range(5, 9)),
    "🗣️ European Languages": list(range(9, 14)),
    "🌎 Spanish & Portuguese": list(range(14, 23)),
    "🌏 Asian Languages": list(range(23, 31)),
    "🎭 Character Voices": list(range(31, 37)),
    "🎤 Singing Voices": list(range(37, 45))
}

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

def check_service_availability():
    try:
        response = requests.get(f"{ENDPOINT}/api/status")
        data = response.json()
        return response.status_code == 200 and data.get('data') and data['data'].get('available')
    except requests.exceptions.RequestException as e:
        print(f"Error querying API status: {e}")
        return False

def generate_audio(text, voice):
    try:
        response = requests.post(f"{ENDPOINT}/api/generation", json={"text": text, "voice": voice})
        if response.status_code == 200:
            data = response.json()
            if data.get('data'):
                # Decode base64-encoded audio data
                return base64.b64decode(data['data'])
            else:
                print(f"Generation failed: {data.get('error', 'Unknown error')}")
                return None
        else:
            print(f"Failed to generate audio: {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Error generating audio: {e}")
        return None
