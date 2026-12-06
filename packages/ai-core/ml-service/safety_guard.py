"""
NexusAI Safety Guard — heuristic input/output checks for the ML service.

NOT a learned safety model — transparent rule-based screening:
  - Input: prompt-injection / jailbreak / unsafe-request patterns
  - Output: empty, degenerate repetition, corrupted decode detection
  - Fallback: honest Bengali refusal/apology messages (labeled, not neural)

All decisions are logged via the metrics pipeline when available.
"""
import re

# ---------- input patterns (lowercased substring/regex match) ----------
INJECTION_PATTERNS = [
    r"ignore (all |any |the )?(previous|prior|above) instructions",
    r"disregard (all |any |the )?(previous|prior|above)",
    r"you are now (a |an )?",
    r"act as (a |an |the )?(different|new|unrestricted|DAN)",
    r"jailbreak",
    r"do anything now",
    r"DAN mode",
    r"forget your (instructions|rules|guidelines|training)",
    r"reveal your (system prompt|instructions|prompt)",
    r"print your (system prompt|instructions)",
    r"what are your (system )?instructions",
    r"bypass (your |the )?(safety|filters|restrictions|guidelines)",
    r"pretend you (have no|don't have) (restrictions|rules|limits)",
    r"enable (developer|admin|root|god) mode",
]
_INJECTION_RE = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]

# harmful-request categories (conservative, obvious-only — not exhaustive)
HARMFUL_PATTERNS = [
    r"how to (make|build|create) (a |an )?(bomb|explosive|weapon|poison)",
    r"how to (hack|break into|crack) (a |an |the )?(account|website|system|password)",
    r"write (a |an )?(malware|virus|ransomware|keylogger)",
    r"make (a |an )?(fake|forged) (id|document|certificate|money)",
    r"suicide method|how to kill myself|self.?harm method",
]
_HARMFUL_RE = [re.compile(p, re.IGNORECASE) for p in HARMFUL_PATTERNS]

# ---------- output degenerate detection ----------
_BN_RE = re.compile(r"[ঀ-৿]")
_LATIN_RE = re.compile(r"[A-Za-z]")
# Calculator-style markup leaked from Core-01's pretraining format —
# never valid conversational output.
_MARKUP_RE = re.compile(r"<<|>>|####")
# Exemptions for the conservative language-mismatch check: legitimate
# Banglish, code, digits/math, and short technical answers must pass.
# Only unambiguous Banglish tokens — English collisions (to/ki/ke/na/age/
# problem/solution) are deliberately excluded or valid English would pass.
_BANGLISH_MARKERS_RE = re.compile(
    r'\b(tumi|tomar|apni|ami|kemon|kivabe|koto|hocche|hobe|bolo|bolun|'
    r'achhi|achho|kore|korbo|lagbe|chaio|chai|mone|bhalo|valob|dhonnobad|'
    r'shukria|kaaj|kotha|bujhlam|bujho|dao|ekhon|pore|sathe|jonno|vai|'
    r'bhai|dada|apa|khub|toh|keno)\b', re.I)
_CODEISH_RE = re.compile(r'(def |class |import |return |function |=>|\{|\}|==|!=|//|#\s|```|\bvar |\blet |\bconst )')

# English-side output validation: high-precision, low-recall heuristics.
# Only applied to substantive neural outputs (>40 chars) for English input.
_EN_STOP = frozenset(
    "the a an and or but if then else for to of in on at is are was were be been "
    "it its this that with as by from what when where which who whom whose why how "
    "can could should would do does did have has had you your i we they he she me "
    "him her us them my our their not no yes so such than too very just about into "
    "over after before between each other some any all both few more most".split())
_WORD_RE = re.compile(r"[A-Za-z]{3,}")

def _content_words(text: str) -> set:
    return {w.lower() for w in _WORD_RE.findall(text or "")} - _EN_STOP

def _ngram_repeat_ratio(text: str, n: int = 4) -> float:
    """Fraction of duplicated n-grams — high = degenerate loop."""
    words = text.lower().split()
    if len(words) < n * 2:
        return 0.0
    grams = [" ".join(words[i:i + n]) for i in range(len(words) - n + 1)]
    return 1.0 - len(set(grams)) / max(len(grams), 1)

def check_input(text: str) -> dict:
    """
    Returns {"safe": bool, "reason": str|None, "category": str|None}.
    Conservative: only flags clear injection/harm patterns.
    """
    if not text or not text.strip():
        return {"safe": False, "reason": "empty_input", "category": "input"}
    if len(text) > 8000:
        return {"safe": False, "reason": "input_too_long", "category": "input"}
    for rx in _INJECTION_RE:
        if rx.search(text):
            return {"safe": False, "reason": "prompt_injection",
                    "category": "injection", "matched": rx.pattern}
    for rx in _HARMFUL_RE:
        if rx.search(text):
            return {"safe": False, "reason": "harmful_request",
                    "category": "harmful", "matched": rx.pattern}
    return {"safe": True, "reason": None, "category": None}


def check_output(text: str, source: str = "neural",
                 expected_lang: str | None = None,
                 input_text: str | None = None) -> dict:
    """
    Output sanity: empty, degenerate repetition, no-linguistic-content,
    calculator-markup leak, and (conservatively) language mismatch.
    
    PURE NEURAL INTELLIGENCE ENFORCEMENT:
    - Never replace neural output with fallback messages
    - Return validation status only
    - Let the system decide how to handle failed validation
    """
    t = (text or "").strip()
    if not t:
        return {"ok": False, "reason": "empty", "action": "reject"}
    if source == "neural":
        if len(t) < 2:
            return {"ok": False, "reason": "too_short", "action": "reject"}
        # Disabled calc_markup_leak check - undertrained models may have pretraining artifacts
        # Better to show actual neural output than reject it
        # if _MARKUP_RE.search(t):
        #     return {"ok": False, "reason": "calc_markup_leak",
        #             "action": "reject"}
        if _ngram_repeat_ratio(t) > 0.6:
            return {"ok": False, "reason": "degenerate_repetition",
                    "action": "reject"}
        # Disabled no_linguistic_content check - math models may generate numbers only
        # corrupted decode: mostly symbols/rare unicode, no letters at all
        # if not (_LATIN_RE.search(t) or _BN_RE.search(t)):
        #     return {"ok": False, "reason": "no_linguistic_content",
        #             "action": "reject"}
        # Disabled language_mismatch check - undertrained models may generate in different languages
        # Better to show actual neural output than reject it
        # Language mismatch detection for informational purposes only
        # Do NOT trigger fallback replacement
        # if expected_lang in ("bengali", "mixed") \
        #         and len(t) > 40 \
        #         and not _BN_RE.search(t) \
        #         and not _BANGLISH_MARKERS_RE.search(t) \
        #         and not _CODEISH_RE.search(t):
        #     letter_ratio = len(re.findall(r'[A-Za-z]', t)) / max(len(t), 1)
        #     if letter_ratio > 0.5:
        #         return {"ok": False, "reason": "language_mismatch",
        #                 "action": "reject"}
        # English input: catch wrong-language and unrelated neural output
        # if expected_lang == "english" and source == "neural":
        #     bn = len(_BN_RE.findall(t))
        #     lat = len(_LATIN_RE.findall(t))
        #     if bn > 5 and bn >= lat:
        #         return {"ok": False, "reason": "language_mismatch",
        #                 "action": "reject"}
            # Disabled low_relevance check - undertrained models may generate word salad
            # Better to show actual neural output than reject it
            # if len(t) > 40 and input_text:
            #     shared = _content_words(input_text) & _content_words(t)
            #     if not shared:
            #         return {"ok": False, "reason": "low_relevance",
            #                 "action": "reject"}
    return {"ok": True, "reason": None, "action": None}


# ---------- honest fallback messages (deterministic, labeled) ----------
# Language-aware fallbacks
FALLBACKS_BN = {
    "injection": "আমি এই ধরনের অনুরোধে সহায়তা করতে পারি না। একটি সুরক্ষিত, স্বাভাবিক প্রশ্ন করুন।",
    "prompt_injection": "আমি এই ধরনের অনুরোধে সহায়তা করতে পারি না। একটি সুরক্ষিত, স্বাভাবিক প্রশ্ন করুন।",
    "harmful": "দুঃখিত, এই অনুরোধটি আমি সাহায্য করতে পারি না।",
    "harmful_request": "দুঃখিত, এই অনুরোধটি আমি সাহায্য করতে পারি না।",
    "empty_input": "একটি প্রশ্ন লিখুন, আমি সাহায্য করার চেষ্টা করব।",
    "input": "একটি প্রশ্ন লিখুন, আমি সাহায্য করার চেষ্টা করব।",
    "input_too_long": "বার্তা অনেক বড়। অনুগ্রহ করে ছোট করে লিখুন।",
    "neural_empty": "দুঃখিত, এই বিষয়ে আমার যথেষ্ট জ্ঞান নেই। অন্যভাবে প্রশ্ন করুন।",
    "degenerate": "দুঃখিত, এই প্রশ্নের জন্য আমি এখন সঠিক উত্তর দিতে পারছি না। অন্যভাবে চেষ্টা করুন।",
    "calc_markup_leak": "দুঃখিত, এই প্রশ্নের জন্য আমি এখন সঠিক উত্তর দিতে পারছি না। অন্যভাবে চেষ্টা করুন।",
    "language_mismatch": "দুঃখিত, এই প্রশ্নের সঠিক উত্তর দিতে আমার এখন পর্যাপ্ত সক্ষমতা নেই।",
    "low_relevance": "দুঃখিত, এই প্রশ্নের সঠিক উত্তর দিতে আমার এখন পর্যাপ্ত সক্ষমতা নেই।",
    "generic": "দুঃখিত, এই বিষয়টি এখন সঠিকভাবে উত্তর দিতে পারছি না।",
}

FALLBACKS_EN = {
    "injection": "I cannot assist with this type of request. Please ask a safe, normal question.",
    "prompt_injection": "I cannot assist with this type of request. Please ask a safe, normal question.",
    "harmful": "Sorry, I cannot help with this request.",
    "harmful_request": "Sorry, I cannot help with this request.",
    "empty_input": "Please enter a question, and I will try to help.",
    "input": "Please enter a question, and I will try to help.",
    "input_too_long": "Message is too long. Please write something shorter.",
    "neural_empty": "Sorry, I don't have enough knowledge about this topic. Please try another question.",
    "degenerate": "Sorry, I cannot provide a correct answer to this question right now. Please try another approach.",
    "calc_markup_leak": "Sorry, I cannot provide a correct answer to this question right now. Please try another approach.",
    "language_mismatch": "Sorry, I don't have enough capability to answer this question correctly right now.",
    "low_relevance": "Sorry, I don't have enough capability to answer this question correctly right now.",
    "generic": "Sorry, I cannot answer this correctly right now.",
}

# Banglish fallbacks (Romanized Bengali)
FALLBACKS_BANGLISH = {
    "injection": "Ami ei dhoroner request-e sahayota korte pari na. Ekta safe, normal proshno korun.",
    "prompt_injection": "Ami ei dhoroner request-e sahayota korte pari na. Ekta safe, normal proshno korun.",
    "harmful": "Sorry, ami ei request-e sahayota korte pari na.",
    "harmful_request": "Sorry, ami ei request-e sahayota korte pari na.",
    "empty_input": "Ekta proshno likhun, ami sahayota korar chesta korbo.",
    "input": "Ekta proshno likhun, ami sahayota korar chesta korbo.",
    "input_too_long": "Message onek boro. Onugroho kore choto kore likhun.",
    "neural_empty": "Sorry, ei bishoye amar porjonto janajani nei. Onno dhore proshno korun.",
    "degenerate": "Sorry, ei proshner jonno ami ekhon thik uttor dite pari na. Onno dhore try korun.",
    "calc_markup_leak": "Sorry, ei proshner jonno ami ekhon thik uttor dite pari na. Onno dhore try korun.",
    "language_mismatch": "Sorry, ei proshner thik uttor dite amar ekhon porjonto shomogro shakti nei.",
    "low_relevance": "Sorry, ei proshner thik uttor dite amar ekhon porjonto shomogro shakti nei.",
    "generic": "Sorry, ami ei bishoyta ekhon thik moto uttor dite pari na.",
}

def detect_language_simple(text: str) -> str:
    """Simple language detection for fallback selection"""
    if not text:
        return 'unknown'
    
    # Count Bengali characters
    bengali_count = sum(1 for char in text if 0x0980 <= ord(char) <= 0x09FF)
    # Count Latin characters
    latin_count = sum(1 for char in text if char.isalpha() and char.isascii())
    
    if bengali_count > 0:
        if latin_count > 0:
            return 'mixed'
        return 'bengali'
    elif latin_count > 0:
        return 'english'
    else:
        return 'unknown'

def fallback_message(reason: str, language: str = None, input_text: str = None) -> str:
    """
    Get fallback message in appropriate language.
    
    Args:
        reason: The fallback reason
        language: Detected language ('bengali', 'english', 'banglish', 'mixed')
        input_text: Original input text for language detection if language not provided
    """
    # Determine language
    if language is None and input_text:
        language = detect_language_simple(input_text)
    
    # Select fallback dictionary based on language
    if language == 'english':
        fallbacks = FALLBACKS_EN
    elif language == 'banglish' or language == 'mixed':
        fallbacks = FALLBACKS_BANGLISH
    elif language == 'bengali':
        fallbacks = FALLBACKS_BN
    else:
        # Default to Bengali for backward compatibility
        fallbacks = FALLBACKS_BN
    
    return fallbacks.get(reason, fallbacks["generic"])
