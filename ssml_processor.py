import re
from typing import Dict, Any
import xml.etree.ElementTree as ET

class SSMLProcessor:
    """SSML processor for advanced TTS formatting"""

    def __init__(self):
        self.supported_tags = {
            's': self._process_sentence,
            'p': self._process_paragraph,
            'break': self._process_break,
            'emphasis': self._process_emphasis,
            'prosody': self._process_prosody,
            'say-as': self._process_say_as,
            'sub': self._process_substitution,
            'phoneme': self._process_phoneme,
            'voice': self._process_voice
        }

    def process_ssml(self, ssml_text: str, provider_name: str) -> str:
        """Process SSML and convert to provider-specific format"""
        if not ssml_text.strip():
            return ssml_text

        # Check if SSML is wrapped properly
        if not ssml_text.startswith('<speak>'):
            ssml_text = f'<speak>{ssml_text}</speak>'

        try:
            # Parse SSML
            root = ET.fromstring(ssml_text)

            # Process based on provider
            if provider_name.lower() == 'google':
                return self._process_google_ssml(root)
            elif provider_name.lower() == 'azure':
                return self._process_azure_ssml(root)
            elif provider_name.lower() == 'openai':
                return self._process_openai_ssml(root)
            else:
                # For providers that don't support SSML, extract plain text
                return self._extract_plain_text(root)

        except ET.ParseError as e:
            # Invalid SSML, return as plain text
            return self._remove_ssml_tags(ssml_text)

    def _process_google_ssml(self, root: ET.Element) -> str:
        """Process SSML for Google Cloud TTS"""
        # Google supports most SSML tags
        return ET.tostring(root, encoding='unicode')

    def _process_azure_ssml(self, root: ET.Element) -> str:
        """Process SSML for Azure Speech Services"""
        # Azure supports most SSML tags with some differences
        return self._transform_azure_ssml(root)

    def _process_openai_ssml(self, root: ET.Element) -> str:
        """Process SSML for OpenAI TTS (limited support)"""
        # OpenAI has minimal SSML support, extract plain text
        return self._extract_plain_text_with_emphasis(root)

    def _extract_plain_text(self, element: ET.Element) -> str:
        """Extract plain text from SSML element"""
        if element.text:
            text = element.text
        else:
            text = ""

        for child in element:
            text += self._extract_plain_text(child)
            if child.tail:
                text += child.tail

        return text

    def _extract_plain_text_with_emphasis(self, element: ET.Element) -> str:
        """Extract text with emphasis markers (for OpenAI)"""
        text_parts = []

        if element.text:
            text_parts.append(element.text)

        for child in element:
            if child.tag == 'emphasis':
                emphasis_text = self._extract_plain_text(child)
                level = child.get('level', 'moderate')
                # Add emphasis indicators for OpenAI
                if level == 'strong':
                    text_parts.append(f"**{emphasis_text}**")
                else:
                    text_parts.append(f"*{emphasis_text}*")
            elif child.tag == 'break':
                text_parts.append("... ")
            else:
                text_parts.append(self._extract_plain_text(child))

            if child.tail:
                text_parts.append(child.tail)

        return "".join(text_parts)

    def _transform_azure_ssml(self, element: ET.Element) -> str:
        """Transform SSML for Azure compatibility"""
        # Azure uses different attributes for some elements
        for child in element:
            if child.tag == 'break':
                # Azure uses 'time' attribute instead of 'duration'
                if 'duration' in child.attrib and 'time' not in child.attrib:
                    child.set('time', child.get('duration'))
                    del child.attrib['duration']

        return ET.tostring(element, encoding='unicode')

    def _remove_ssml_tags(self, text: str) -> str:
        """Remove all SSML tags, keep only text content"""
        # Remove <speak> tags
        text = re.sub(r'</?speak>', '', text)
        # Remove other tags and keep content
        return re.sub(r'<[^>]+>', '', text)

    def _process_sentence(self, element: ET.Element) -> str:
        """Process <s> tag"""
        return self._extract_plain_text(element) + ". "

    def _process_paragraph(self, element: ET.Element) -> str:
        """Process <p> tag"""
        return self._extract_plain_text(element) + "\n\n"

    def _process_break(self, element: ET.Element) -> str:
        """Process <break> tag"""
        time = element.get('time', element.get('duration', '500ms'))
        return f"<break time='{time}'/>"

    def _process_emphasis(self, element: ET.Element) -> str:
        """Process <emphasis> tag"""
        level = element.get('level', 'moderate')
        text = self._extract_plain_text(element)
        return f"<emphasis level='{level}'>{text}</emphasis>"

    def _process_prosody(self, element: ET.Element) -> str:
        """Process <prosody> tag"""
        rate = element.get('rate', element.get('speed'))
        pitch = element.get('pitch')
        volume = element.get('volume')

        attributes = []
        if rate:
            attributes.append(f"rate='{rate}'")
        if pitch:
            attributes.append(f"pitch='{pitch}'")
        if volume:
            attributes.append(f"volume='{volume}'")

        text = self._extract_plain_text(element)
        attr_str = f" {' '.join(attributes)}" if attributes else ""

        return f"<prosody{attr_str}>{text}</prosody>"

    def _process_say_as(self, element: ET.Element) -> str:
        """Process <say-as> tag"""
        interpret_as = element.get('interpret-as')
        format_ = element.get('format', '')

        attributes = f"interpret-as='{interpret_as}'"
        if format_:
            attributes += f" format='{format_}'"

        text = self._extract_plain_text(element)
        return f"<say-as {attributes}>{text}</say-as>"

    def _process_substitution(self, element: ET.Element) -> str:
        """Process <sub> tag"""
        alias = element.get('alias', '')
        if alias:
            return alias
        return self._extract_plain_text(element)

    def _process_phoneme(self, element: ET.Element) -> str:
        """Process <phoneme> tag"""
        # Most providers don't support custom phonemes, return original text
        return self._extract_plain_text(element)

    def _process_voice(self, element: ET.Element) -> str:
        """Process <voice> tag"""
        name = element.get('name', '')
        text = self._extract_plain_text(element)
        if name:
            return f"<voice name='{name}'>{text}</voice>"
        return text

class TextProcessor:
    """Advanced text processing utilities"""

    @staticmethod
    def normalize_text(text: str) -> str:
        """Normalize text for TTS processing"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())

        # Handle abbreviations
        abbreviations = {
            r'\bMr\.\s': 'Mister ',
            r'\bMrs\.\s': 'Missus ',
            r'\bDr\.\s': 'Doctor ',
            r'\bSt\.\s': 'Saint ',
            r'\bAve\.\s': 'Avenue ',
            r'\bRd\.\s': 'Road ',
            r'\bBlvd\.\s': 'Boulevard ',
            r'\betc\.\s': 'et cetera ',
            r'\bi\.e\.\s': 'that is ',
            r'\be\.g\.\s': 'for example '
        }

        for pattern, replacement in abbreviations.items():
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

        # Handle numbers
        text = TextProcessor._expand_numbers(text)

        # Handle special characters
        text = text.replace('&', 'and')
        text = text.replace('%', 'percent')
        text = text.replace('$', 'dollar ')

        return text

    @staticmethod
    def _expand_numbers(text: str) -> str:
        """Expand numbers to words (basic implementation)"""
        # Simple number to words conversion
        number_words = {
            '0': 'zero', '1': 'one', '2': 'two', '3': 'three', '4': 'four',
            '5': 'five', '6': 'six', '7': 'seven', '8': 'eight', '9': '9',
            '10': 'ten'
        }

        # Replace standalone numbers
        for num, word in number_words.items():
            text = re.sub(r'\b' + num + r'\b', word, text)

        return text

    @staticmethod
    def add_pauses(text: str, pause_length: str = 'medium') -> str:
        """Add pauses at punctuation marks"""
        pause_map = {
            'short': ('200ms', ['.']),
            'medium': ('500ms', ['.', '?', '!']),
            'long': ('1000ms', ['.', '?', '!', '\n'])
        }

        pause_time, punctuation = pause_map.get(pause_length, pause_map['medium'])

        for punct in punctuation:
            text = text.replace(punct, f'{punct}<break time="{pause_time}"/>')

        return text

    @staticmethod
    def break_long_text(text: str, max_length: int = 300) -> list:
        """Break long text into smaller chunks"""
        words = text.split()
        chunks = []
        current_chunk = []

        for word in words:
            current_chunk.append(word)
            if len(' '.join(current_chunk).encode('utf-8')) > max_length:
                current_chunk.pop()  # Remove the last word
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]

        if current_chunk:
            chunks.append(' '.join(current_chunk))

        return chunks

# SSML templates for common use cases
class SSMLTemplates:
    """Predefined SSML templates"""

    @staticmethod
    def news_article(title: str, body: str) -> str:
        """Template for news articles"""
        return f"""
        <speak>
            <s><emphasis level="strong">{title}</emphasis></s>
            <pause time="1000ms"/>
            <p>{body}</p>
        </speak>
        """

    @staticmethod
    def story narration(narrator: str, dialogue: str, action: str) -> str:
        """Template for story narration"""
        return f"""
        <speak>
            <p>{narrator}</p>
            <pause time="500ms"/>
            <prosody rate="slow" pitch="-10%"><emphasis level="moderate">"{dialogue}"</emphasis></prosody>
            <pause time="300ms"/>
            <s>{action}</s>
        </speak>
        """

    @staticmethod
    def instructions(steps: list) -> str:
        """Template for step-by-step instructions"""
        ssml_parts = ["<speak>"]
        for i, step in enumerate(steps, 1):
            ssml_parts.append(f"<p>Step {i}: {step}</p>")
            ssml_parts.append("<break time='800ms'/>")
        ssml_parts.append("</speak>")
        return ''.join(ssml_parts)

    @staticmethod
    def phone_number(number: str) -> str:
        """Template for phone number reading"""
        formatted_number = ' '.join(number)
        return f"<speak><say-as interpret-as='telephone'>{formatted_number}</say-as></speak>"

    @staticmethod
    def date_time(date: str, time: str = None) -> str:
        """Template for date and time reading"""
        ssml = f"<speak><say-as interpret-as='date' format='ymd'>{date}</say-as>"
        if time:
            ssml += f" <say-as interpret-as='time' format='hms'>{time}</say-as>"
        ssml += "</speak>"
        return ssml