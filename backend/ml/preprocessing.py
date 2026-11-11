import re
from typing import List

# Common spelling variants and Hinglish transliteration dictionary
SPELLING_MAPPINGS = {
    "venders": "vendors",
    "vender": "vendor",
    "foothpath": "footpath",
    "fotpath": "footpath",
    "futpath": "footpath",
    "encrochment": "encroachment",
    "encroachmnt": "encroachment",
    "stretlight": "streetlight",
    "streetlite": "streetlight",
    "streetlamp": "streetlight",
    "pothol": "pothole",
    "pathole": "pothole",
    "garbge": "garbage",
    "garbidge": "garbage",
    "thela": "vendor stall cart",
    "thele": "vendor stall carts",
    "kabja": "encroachment occupation",
    "kabza": "encroachment occupation",
    "nala": "drain sewerage",
    "naala": "drain sewerage",
    "gaddha": "pothole road damage",
    "gaddhe": "potholes road damage",
    "machar": "mosquito health hazard",
    "pani": "water supply",
    "paani": "water supply",
    "batti": "light streetlight",
    "ped": "tree",
    "perd": "tree",
    "dukan": "shop store",
    "dukaan": "shop store",
    "dukano": "shops stores",
    "sadak": "road street",
    "raste": "road street pathway",
    "rasta": "road street pathway",
    "badbu": "smell odor garbage overflow",
    "badboo": "smell odor garbage overflow",
    "kachra": "garbage waste trash",
    "kachre": "garbage waste trash",
    "pr": "par on",
    "pe": "par on"
}

def preprocess_text(text: str) -> str:
    """
    Normalizes complaint text for ML feature extraction.
    Handles lowercase conversion, punctuation removal, repeated character normalization,
    and maps common spelling variations and Hinglish transliterations.
    """
    if not text:
        return ""

    text = text.lower()
    # Normalize punctuation and special characters
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    
    # Split into words and substitute mapped terms
    tokens = text.split()
    normalized_tokens: List[str] = []
    for token in tokens:
        if token in SPELLING_MAPPINGS:
            normalized_tokens.append(SPELLING_MAPPINGS[token])
        else:
            # Strip excessive repeated letters (e.g., "soooon" -> "soon")
            clean_token = re.sub(r'(.)\1{2,}', r'\1\1', token)
            normalized_tokens.append(clean_token)

    return " ".join(normalized_tokens).strip()

class CustomTextPreprocessor:
    """
    Sklearn-compatible callable transformer for text preprocessing pipeline.
    """
    def __call__(self, texts: List[str]) -> List[str]:
        return [preprocess_text(t) for t in texts]
