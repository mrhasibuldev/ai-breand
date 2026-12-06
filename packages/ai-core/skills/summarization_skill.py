"""
Summarization Skill
Simple text summarization using length-based extraction

Creator: Hasibul Only
"""
def execute(input_data, context):
    """Summarize text by extracting key sentences"""
    text = input_data.get("text", "")
    max_sentences = input_data.get("max_sentences", 3)
    
    if not text:
        return {"summary": "", "error": "No text provided"}
    
    # Split into sentences
    sentences = [s.strip() for s in text.split('.') if s.strip()]
    
    if len(sentences) <= max_sentences:
        summary = '. '.join(sentences)
    else:
        # Take first and last sentences, plus middle sample
        middle_idx = len(sentences) // 2
        selected = [sentences[0], sentences[middle_idx], sentences[-1]]
        summary = '. '.join(selected)
    
    return {
        "summary": summary,
        "original_length": len(text),
        "summary_length": len(summary),
        "sentence_count": len(sentences)
    }
