"""
Language Detection Skill
Simple language detection using character set analysis

Creator: Hasibul Only
"""
def execute(input_data, context):
    """Detect language of text"""
    text = input_data.get("text", "")
    
    # Bengali script detection
    bengali_chars = set(text) & set("অআইঈউঊঋঌএঐওঔকখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহ")
    if bengali_chars:
        return {"language": "bengali", "confidence": 0.9}
    
    # Banglish detection
    banglish_words = ["tumi", "ami", "kemon", "ache", "bhai", "apni", "tmar"]
    if any(word in text.lower() for word in banglish_words):
        return {"language": "banglish", "confidence": 0.7}
    
    return {"language": "english", "confidence": 0.8}
