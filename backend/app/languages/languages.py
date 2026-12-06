"""Supported languages for Vidhya Bot (14 major Indian languages + English)."""
from __future__ import annotations

from typing import Dict

# ISO 639-1 / common codes -> human readable name + native name
LANGUAGES: Dict[str, Dict[str, str]] = {
    "en": {"name": "English", "native": "English"},
    "hi": {"name": "Hindi", "native": "हिन्दी"},
    "gu": {"name": "Gujarati", "native": "ગુજરાતી"},
    "mr": {"name": "Marathi", "native": "मराठी"},
    "bn": {"name": "Bengali", "native": "বাংলা"},
    "ta": {"name": "Tamil", "native": "தமிழ்"},
    "te": {"name": "Telugu", "native": "తెలుగు"},
    "kn": {"name": "Kannada", "native": "ಕನ್ನಡ"},
    "ml": {"name": "Malayalam", "native": "മലയാളം"},
    "pa": {"name": "Punjabi", "native": "ਪੰਜਾਬੀ"},
    "or": {"name": "Odia", "native": "ଓଡ଼ିଆ"},
    "as": {"name": "Assamese", "native": "অসমীয়া"},
    "ur": {"name": "Urdu", "native": "اردو"},
    "sa": {"name": "Sanskrit", "native": "संस्कृतम्"},
}


def language_name(code: str) -> str:
    return LANGUAGES.get(code, {}).get("name", code)


def is_supported(code: str) -> bool:
    return code in LANGUAGES
