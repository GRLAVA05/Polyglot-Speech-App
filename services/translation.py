"""
translation.py
-------------------
Module de traduction rapide et fiable utilisant la langue détectée par le GMM.
"""

from deep_translator import MyMemoryTranslator, GoogleTranslator

MYMEMORY_CODES = {
    "ar": "ar-SA",
    "en": "en-US",
    "fr": "fr-FR",
    "de": "de-DE",
    "ja": "ja-JP",
    "Ar": "ar-SA",
    "En": "en-US",
    "Fr": "fr-FR",
    "Ge": "de-DE",
    "Ja": "ja-JP"
}

def translate_text(text, target_lang, source_lang="auto"):
    if not text or text.startswith("["):
        return text

    # 1. Traduction directe via MyMemory en utilisant la langue détectée par le GMM
    try:
        src_full = MYMEMORY_CODES.get(source_lang, "en-US")
        tgt_full = MYMEMORY_CODES.get(target_lang, target_lang)
        if src_full == tgt_full:
            return text
        translator = MyMemoryTranslator(source=src_full, target=tgt_full)
        res = translator.translate(text)
        if res and "MYMEMORY" not in res.upper():
            return res
    except Exception:
        pass

    # 2. Secours avec GoogleTranslator
    try:
        return GoogleTranslator(source='auto', target=target_lang).translate(text)
    except Exception as e:
        return f"[Erreur de traduction : {e}]"