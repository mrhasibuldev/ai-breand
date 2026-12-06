"""
Translation Skill
Simple translation using word-level mapping (deterministic, not neural)

Creator: Hasibul Only
"""
def execute(input_data, context):
    """Simple translation using basic word mapping"""
    text = input_data.get("text", "")
    target_lang = input_data.get("target_language", "english")
    
    if not text:
        return {"error": "No text provided"}
    
    # Basic word-level translation dictionary (deterministic, not neural)
    translations = {
        "hello": {"bengali": "হ্যালো", "spanish": "hola"},
        "world": {"bengali": "বিশ্ব", "spanish": "mundo"},
        "thank": {"bengali": "ধন্যবাদ", "spanish": "gracias"},
        "you": {"bengali": "তোমাকে", "spanish": "gracias"},
        "welcome": {"bengali": "স্বাগতম", "spanish": "bienvenido"},
        "good": {"bengali": "ভাল", "spanish": "bueno"},
        "morning": {"bengali": "সকাল", "spanish": "mañana"},
        "night": {"bengali": "রাত", "spanish": "noche"},
    }
    
    words = text.split()
    translated_words = []
    
    for word in words:
        word_lower = word.lower().rstrip(".,!?")
        if word_lower in translations and target_lang in translations[word_lower]:
            translated = translations[word_lower][target_lang]
            # Preserve punctuation
            if word.endswith((".", "!", "?")):
                translated += word[-1]
            translated_words.append(translated)
        else:
            translated_words.append(word)
    
    return {
        "translated_text": " ".join(translated_words),
        "source_language": "english",
        "target_language": target_lang,
        "method": "deterministic_word_mapping",
        "note": "Basic word-level translation, not neural model-based"
    }
