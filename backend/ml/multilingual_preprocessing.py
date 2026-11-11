import re
import unicodedata
from typing import Dict, Any

# Common citizen spelling and Roman script normalization mappings
SPELLING_MAPPINGS = {
    # English/General typos
    "venders": "vendors",
    "vender": "vendor",
    "foothpath": "footpath",
    "foot path": "footpath",
    "pothol": "pothole",
    "pot hole": "pothole",
    "gargabe": "garbage",
    "drainige": "drainage",
    "encrochment": "encroachment",
    "street light": "streetlight",
    "streetlamps": "streetlight",
    
    # Roman Marathi spelling normalizations
    "kachryachi": "kachra",
    "kachrachi": "kachra",
    "kachraa": "kachra",
    "kachryacha": "kachra",
    "kachryat": "kachra",
    "gadi": "gadi",
    "gaadi": "gadi",
    "ajun": "ajun",
    "aali": "aali",
    "aleali": "aali",
    "aala": "aali",
    "nahiu": "nahi",
    "rastyavar": "rastyavar",
    "rastyavari": "rastyavar",
    "khadda": "pothole",
    "khadde": "pothole",
    "gaddha": "pothole",
    "feriwalyanni": "feriwala",
    "feriwale": "feriwala",
    "atikraman": "encroachment",
    "thela": "stall",
    "thele": "stall",
    "paanee": "pani",
    "panyachi": "pani",
    "panyamule": "pani",
    "tumbla": "block",
    "jhad": "tree",
    "jhadachi": "tree",
}

# Devanagari Marathi morphological stemming / normalization map
MARATHI_INFLECTION_MAP = {
    "कचऱ्याची": "कचरा",
    "कचऱ्याचा": "कचरा",
    "कचऱ्यात": "कचरा",
    "कचरे": "कचरा",
    "रस्त्यावर": "रस्ता",
    "रस्त्यावरील": "रस्ता",
    "रस्त्याची": "रस्ता",
    "रस्त्यावरच्या": "रस्ता",
    "गटारात": "गटार",
    "गटारातील": "गटार",
    "गटाराची": "गटार",
    "नाल्यातून": "नाला",
    "नाल्यात": "नाला",
    "नाल्याची": "नाला",
    "पाण्याची": "पाणी",
    "पाण्यामुळे": "पाणी",
    "पाण्यात": "पाणी",
    "झाडाची": "झाड",
    "झाडाच्या": "झाड",
    "झाडावरून": "झाड",
    "नळाला": "नळ",
    "नळाचे": "नळ",
    "नळातून": "नळ",
    "दिवे": "दिवा",
    "दिव्याची": "दिवा",
    "दिव्यांची": "दिवा",
    "भाटक्या": "कुत्रा",
    "भटक्या": "कुत्रा",
    "कुत्र्यांचा": "कुत्रा",
    "कुत्रे": "कुत्रा",
    "गाडी": "गाडी",
    "गाड्या": "गाडी",
}

# Lexical indicators for 8 language detection
DEVANAGARI_MARATHI_WORDS = {
    "आहे", "नाही", "रस्त्यावर", "फेरीवाल्यांनी", "खड्डा", "तुंबला", "गळती", 
    "झाड", "दिवा", "कचरा", "कचऱ्याची", "होता", "झाला", "पाण्याची", "हातगाड्या", 
    "अतिक्रमण", "सांडपाणी", "गटार", "वीज", "लावल", "पडला", "आली", "अजून", "आम्च्या", "परिसरात"
}

DEVANAGARI_HINDI_WORDS = {
    "है", "गड्ढा", "ठेले", "नाला", "कब्जा", "दुकान", "सड़क", "पानी", 
    "बंद", "कचरा", "रहा", "रही", "गया", "लगा", "हैं", "अवैध", "फुटपाथ", "इलाके", "हमारे"
}

ROMAN_MARATHI_WORDS = {
    "aahe", "ahe", "motha", "khadda", "padla", "rastyavar", "feriwalyanni", 
    "atikraman", "kele", "thele", "lavle", "panyachi", "leakage", "hot", 
    "tumbla", "jhad", "varti", "dane", "ghaan", "kachryachi", "aali", "ajun", "aamchya"
}

HINGLISH_WORDS = {
    "hai", "hein", "pe", "par", "bada", "ne", "kar", "ho", "raha", "rahi", 
    "gaya", "laga", "diya", "ki", "ka", "se", "bohot", "bahut", "wala", 
    "wale", "phootpath", "kachre", "aayi"
}

def detect_language(text: str) -> Dict[str, Any]:
    if not text or not text.strip():
        return {"language": "English", "code": "en", "confidence": 0.50}

    devanagari_chars = len(re.findall(r'[\u0900-\u097F]', text))
    total_chars = len(re.findall(r'\w', text))
    words = set(re.findall(r'\b\w+\b', text.lower()))

    if devanagari_chars > 0 and total_chars > 0:
        ratio = devanagari_chars / total_chars
        if ratio > 0.3:
            marathi_matches = len(words.intersection(DEVANAGARI_MARATHI_WORDS))
            hindi_matches = len(words.intersection(DEVANAGARI_HINDI_WORDS))
            has_english_words = any(len(re.findall(r'[a-zA-Z]', w)) > 2 for w in words)

            if has_english_words:
                if marathi_matches >= hindi_matches:
                    return {"language": "Mixed Marathi + English", "code": "mr-en", "confidence": 0.95}
                return {"language": "Mixed Hindi + English", "code": "hi-en", "confidence": 0.95}

            if marathi_matches >= hindi_matches:
                return {"language": "Marathi", "code": "mr", "script": "Devanagari", "confidence": 0.96}
            elif hindi_matches > 0:
                return {"language": "Hindi", "code": "hi", "script": "Devanagari", "confidence": 0.96}
            else:
                return {"language": "Marathi", "code": "mr", "script": "Devanagari", "confidence": 0.90}

    # Roman Script evaluation
    r_marathi_score = len(words.intersection(ROMAN_MARATHI_WORDS))
    hinglish_score = len(words.intersection(HINGLISH_WORDS))
    
    english_words = {"there", "is", "a", "the", "on", "road", "water", "garbage", "street", "light", "blocking", "occupied", "damage", "broken"}
    english_score = len(words.intersection(english_words))

    if r_marathi_score > 0 and r_marathi_score >= hinglish_score:
        if english_score > 0:
            return {"language": "Mixed Marathi + English", "code": "mr-Latn-en", "confidence": 0.92}
        return {"language": "Roman Marathi", "code": "mr-Latn", "script": "Latin", "confidence": 0.94}
    elif hinglish_score > 0:
        if english_score > 0:
            return {"language": "Mixed Hindi + English", "code": "hi-Latn-en", "confidence": 0.92}
        return {"language": "Hinglish", "code": "hi-Latn", "script": "Latin", "confidence": 0.94}
    elif english_score > 0:
        return {"language": "English", "code": "en", "script": "Latin", "confidence": 0.95}

    return {"language": "English", "code": "en", "confidence": 0.85}

def normalize_multilingual_text(text: str) -> str:
    if not text:
        return ""
        
    # Devanagari Unicode Normalization (NFKC)
    text = unicodedata.normalize('NFKC', text)
    
    # Lowercase text (for English/Latin script)
    text_lower = text.lower()
    
    # Apply Marathi inflection stemming / normalization
    for inflected_word, base_word in MARATHI_INFLECTION_MAP.items():
        text_lower = text_lower.replace(inflected_word, base_word)
    
    # Apply Roman spelling correction mappings
    for raw_word, normalized_word in SPELLING_MAPPINGS.items():
        text_lower = re.sub(rf'\b{raw_word}\b', normalized_word, text_lower)
        
    # Collapse multiple whitespace
    cleaned = re.sub(r'\s+', ' ', text_lower).strip()
    return cleaned

