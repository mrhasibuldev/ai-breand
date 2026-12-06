"""Deterministic Bengali (Unicode) -> Latin (Banglish) transliteration.

Rule-based phonetic mapping. No AI, no external service.
Produces a canonical Latin form plus controlled spelling variants.
Transliteration is NOT guaranteed reversible — callers must preserve the
original Bengali text and record ambiguity.
"""
import unicodedata

# Bengali Unicode block: U+0980–U+09FF. Map to common Banglish phonemes.
CHAR_MAP = {
    'অ': 'o', 'আ': 'a', 'ই': 'i', 'ঈ': 'i', 'উ': 'u', 'ঊ': 'u',
    'ঋ': 'ri', 'এ': 'e', 'ঐ': 'oi', 'ও': 'o', 'ঔ': 'ou',
    'ক': 'k', 'খ': 'kh', 'গ': 'g', 'ঘ': 'gh', 'ঙ': 'ng',
    'চ': 'ch', 'ছ': 'chh', 'জ': 'j', 'ঝ': 'jh', 'ঞ': 'n',
    'ট': 't', 'ঠ': 'th', 'ড': 'd', 'ঢ': 'dh', 'ণ': 'n',
    'ত': 't', 'থ': 'th', 'দ': 'd', 'ধ': 'dh', 'ন': 'n',
    'প': 'p', 'ফ': 'ph', 'ব': 'b', 'ভ': 'bh', 'ম': 'm',
    'য': 'j', 'র': 'r', 'ল': 'l', 'শ': 'sh', 'ষ': 'sh', 'স': 'sh', 'হ': 'h',
    'য়': 'y', 'ড়': 'r', 'ঢ়': 'rh', 'ঽ': "'",
    'া': 'a', 'ি': 'i', 'ী': 'i', 'ু': 'u', 'ূ': 'u', 'ৃ': 'ri',
    'ে': 'e', 'ৈ': 'oi', 'ো': 'o', 'ৌ': 'ou',
    'ং': 'ng', 'ঃ': 'h', 'ঁ': 'n',
    '়': '', '্': '', 'া': 'a',
}

# Virama-based conjuncts are simplified: we transliterate base chars and
# let the vowel signs carry pronunciation. This is approximate by design.

# Controlled spelling variants: canonical -> allowed alternates.
# Applied deterministically by variant index, never randomly uncontrolled.
VARIANTS = {
    'bhalo': ['valo'], 'achi': ['asi'], 'kemon': ['kmn'], 'tumi': ['tumy'],
    'amar': ['amr'], 'keno': ['kno'], 'konta': ['koto'], 'kotha': ['kotha'],
    'shahajjo': ['shahajjo', 'sohojjo'], 'boi': ['boi', 'boi'],
    'kaj': ['kaj'], 'ajke': ['ajke', 'aajke'], 'apni': ['apni', 'apnii'],
    'dhonnobad': ['dhonnobad'], 'bhalo': ['bhalo', 'valo'],
    'bhai': ['bhai'], 'apa': ['apa', 'apna'], 'ki': ['ki', 'kee'],
    'kivabe': ['kivabe', 'ki bhabe'], 'kokhon': ['kokhon', 'kokhon'],
    'tohfa': ['tohfa'], 'accha': ['accha', 'acha', 'thik'],
    'nai': ['nai', 'nei'], 'hobe': ['hobe', 'hoobe'],
}

NUM_WORDS = {
    '০': '0', '১': '1', '২': '2', '৩': '3', '৪': '4',
    '৫': '5', '৬': '6', '৭': '7', '৮': '8', '৯': '9',
}

PUNCT_MAP = {'।': '.', '॥': '..', '؟': '?', '،': ','}


def normalize_bengali(text):
    """NFC-normalize Bengali text."""
    return unicodedata.normalize('NFC', text)


def bn_to_latin(text, variant_idx=0):
    """Transliterate Bengali text to canonical Latin (Banglish).

    Returns (latin_text, ambiguity_flags). Unknown chars are preserved.
    variant_idx selects controlled spelling variants deterministically.
    """
    text = normalize_bengali(text)
    out = []
    ambiguous = []
    for ch in text:
        if ch in NUM_WORDS:
            out.append(NUM_WORDS[ch])
        elif ch in PUNCT_MAP:
            out.append(PUNCT_MAP[ch])
        elif ch in CHAR_MAP:
            out.append(CHAR_MAP[ch])
        elif ch == ' ':  # shad/bengali space handled as space
            out.append(' ')
        elif ch.isascii():
            out.append(ch)  # keep English/numbers as-is (code-switch input)
        else:
            out.append(ch)
            ambiguous.append(ch)
    latin = ''.join(out)
    latin = _apply_variants(latin, variant_idx)
    # tidy spacing around punctuation
    import re
    latin = re.sub(r'\s+([.?,!?])', r'\1', latin)
    latin = re.sub(r'([.?!])([^\s])', r'\1 \2', latin)
    return latin.strip(), ambiguous


def _apply_variants(text, idx):
    """Apply controlled variant substitution. idx=0 -> canonical,
    idx>0 cycles through VARIANTS alternates for present words."""
    if idx == 0:
        return text
    words = text.split(' ')
    changed = 0
    for i, w in enumerate(words):
        base = w.strip('.,?!')
        if base in VARIANTS and len(VARIANTS[base]) > 1:
            alt = VARIANTS[base][min(idx, len(VARIANTS[base]) - 1)]
            if alt != base:
                words[i] = w.replace(base, alt, 1)
                changed += 1
    return ' '.join(words)


def detect_script(text):
    """Return 'bengali' | 'latin' | 'mixed' | 'unknown'."""
    has_bn = any('ঀ' <= c <= '৿' for c in text)
    has_lat = any(c.isascii() and c.isalpha() for c in text)
    if has_bn and has_lat:
        return 'mixed'
    if has_bn:
        return 'bengali'
    if has_lat:
        return 'latin'
    return 'unknown'
