"""
Text Analysis Skill
Analyze text structure, sentiment, and patterns

Creator: Hasibul Only
"""
def execute(input_data, context):
    """Analyze text for structure and patterns"""
    text = input_data.get("text", "")

    if not text:
        return {"error": "No text provided"}

    # Basic text analysis
    words = text.split()
    sentences = [s.strip() for s in text.split('.') if s.strip()]
    chars = len(text)

    # Simple sentiment (word-based)
    positive_words = ["good", "great", "excellent", "amazing", "wonderful", "positive"]
    negative_words = ["bad", "terrible", "awful", "horrible", "negative", "poor"]

    positive_count = sum(1 for word in words if word.lower() in positive_words)
    negative_count = sum(1 for word in words if word.lower() in negative_words)

    if positive_count > negative_count:
        sentiment = "positive"
    elif negative_count > positive_count:
        sentiment = "negative"
    else:
        sentiment = "neutral"

    return {
        "word_count": len(words),
        "sentence_count": len(sentences),
        "character_count": chars,
        "avg_word_length": chars / len(words) if words else 0,
        "sentiment": sentiment,
        "positive_words": positive_count,
        "negative_words": negative_count
    }
