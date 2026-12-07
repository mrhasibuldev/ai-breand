# =============================================================================
# NEXUSAI MULTI-MODEL — CENTRAL BRAIN / ROUTER
# Language-aware, registry-driven model selection. Lazy loading, provenance.
# =============================================================================
import re, time, os
from model_registry import registry

# ------------------------- language detection -------------------------
BENGALI_SCRIPT = re.compile(r'[ঀ-৿]')
# Banglish markers: romanized Bengali function words common in BD chat
BANGLISH_MARKERS = re.compile(
    r'\b(tumi|tomar|apni|ami|kemon|kivabe|kivabe|koto|kotok|khub|hocche|hobe|'
    r'ki|na|bolun|bolo|achhi|achho|kore|korbo|lagbe|chaio|chai|mone|'
    r'bhalo|valob|dhonnobad|shukria|kaaj|kotha|problem|solution|'
    r'bujhlam|bujho|dao|ekhon|age|pore|sathe|char|jonno|paro|bujhte|bangla|'
    r'amake|example|explain|give|diye|kaj|kore)\b', re.I)
EN_ONLY = re.compile(r'^[a-zA-Z0-9\s\.,!?;:\'"()\-]+$')

def detect_language_v2(text: str) -> dict:
    """Returns {lang, confidence, reason}. lang in bengali|english|banglish|mixed|unknown."""
    if not text or not text.strip():
        return {"lang":"unknown","confidence":0.0,"reason":"empty"}
    t=text.strip()
    bn=len(BENGALI_SCRIPT.findall(t))
    lat=len(re.findall(r'[A-Za-z]',t))

    # Bengali detection - more lenient for short queries
    if bn>0:
        # If there's any Bengali script, classify as Bengali (even short queries)
        return {"lang":"bengali","confidence":0.95,"reason":"bengali script"}

    if lat>0:
        if BANGLISH_MARKERS.search(t) and len(t.split())>=2:
            hits=len(BANGLISH_MARKERS.findall(t))
            # Require at least 2 Banglish markers to classify as Banglish
            # (avoids false positives on common English words like "how", "explain")
            if hits >= 2:
                conf=min(0.5+0.1*hits,0.9)
                return {"lang":"banglish","confidence":conf,"reason":f"{hits} banglish markers"}
        return {"lang":"english","confidence":0.8,"reason":"latin script"}
    return {"lang":"unknown","confidence":0.3,"reason":"no letters"}

# ------------------------- intent (lightweight) -------------------------
MATH_PATTERNS = [
    re.compile(r'(\d+)\s*(plus|minus|times|multiplied by|divided by|% of|percent of)\s*(\d+)',re.I),
    re.compile(r'what is\s+(\d+)\s*(\+|\-|x|×|\*)\s*(\d+)',re.I),
]
GREETING = re.compile(r'^(hi+|hello+|hey+|good (morning|afternoon|evening)|সুপ্রভাত|শুভ|হ্যালো|হাই|নমস্কার|আসসালামু|kemon acho|tumi kemon)',re.I)
THANKS  = re.compile(r'(thank|thanks|ধন্যবাদ|shukria)',re.I)
BYE     = re.compile(r'(bye|goodbye|farewell|viday|biday)',re.I)
IDENTITY= re.compile(r'(your name|who are you|who created|তোমার নাম|তোমাকে কে|ke create|ke banay|ke toiri)',re.I)
CAPABILITY=re.compile(r'(what can you do|your (capabilities|features)|capability|kemon help|sahaajjo)',re.I)
KNOWLEDGE = re.compile(r'(what is|what are|define|explain|describe|summarize|summary|classify|category|meaning of|বুঝাও|ব্যাখ্যা|বর্ণনা|সারাংশ)',re.I)
REASONING = re.compile(r'(if .+ then|suppose|assume|order|arrange|sequence|logic|logical|constraint|plan|steps to|which is (better|best|more|less)|compare|comparison|because|therefore|conclusion)',re.I)

# Bengali digits ০-৯ -> ASCII 0-9 so math detection/tools see real numbers.
_BN_DIGIT_TRANS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
def _norm_bn_digits(t: str) -> str:
    return t.translate(_BN_DIGIT_TRANS)

# Bengali math vocabulary (division/multiplication/add/subtract/percent and
# common word-problem markers). Requires a digit to be present to classify
# as MATH — avoids hijacking ordinary Bengali sentences containing যোগ etc.
BENGALI_MATH_RE = re.compile(
    r'(ভাগ|গুণ|যোগ|বিয়োগ|বিয়োগ|সমান\s*ভাগ|শতকরা|জনের\s*মধ্যে|প্রতি\s*জনে|বিক্রি|দিল|খরচ|হারাল|উধার)')

def classify_intent_v2(text: str, lang: str) -> str:
    t=text.strip()
    if GREETING.match(t): return "GREETING"
    if BYE.search(t): return "FAREWELL"
    if THANKS.search(t): return "THANKS"
    if IDENTITY.search(t): return "IDENTITY"
    if CAPABILITY.search(t): return "CAPABILITY"
    mn=_norm_bn_digits(t)
    if any(p.search(mn) for p in MATH_PATTERNS): return "MATH"
    if BENGALI_MATH_RE.search(t) and re.search(r'\d', mn): return "MATH"
    # digit OPERATOR digit + question marker -> math (covers "১২ × ৮ কত?").
    # '-' excluded: hyphenated numbers ("2-3 cats") are not arithmetic.
    if re.search(r'\d\s*[+×x*/÷]\s*\d', mn) \
            and re.search(r'কত|কয়|কতট|what|equal|\?', t, re.I): return "MATH"
    if REASONING.search(t): return "REASONING"
    if KNOWLEDGE.search(t): return "KNOWLEDGE"
    if re.match(r'^(what|how|why|when|where|who|which|is|are|can|does|do)\b',t,re.I): return "GENERAL_QUESTION"
    if re.match(r'^(কী|কি|কেন|কিভাবে|কীভাবে|কত|কোথায়|কে|কখন)\b',t): return "GENERAL_QUESTION"
    if lang in ("banglish","mixed") and re.search(r'\?',t): return "GENERAL_QUESTION"
    return "CHAT"

# ------------------------- math tool (labeled, deterministic) -----------
def try_math_tool(text: str):
    """Deterministic arithmetic ONLY. Returns (answer,used) — never neural.
    Bengali digits are normalized to ASCII first; Bengali math keywords and
    two simple word-problem shapes (equal-share division, give-away
    subtraction) are handled conservatively."""
    text=_norm_bn_digits(text)
    m=re.search(r'(\d+)\s*(?:\+|plus|যোগ)\s*(\d+)',text,re.I)
    if m: return str(int(m.group(1))+int(m.group(2))),True
    m=re.search(r'(\d+)\s*(?:\-|minus|বিয়োগ|বিয়োগ)\s*(\d+)',text,re.I)
    if m: return str(int(m.group(1))-int(m.group(2))),True
    m=re.search(r'(\d+)\s*(?:x|×|\*|times|multiplied by|গুণ)\s*(\d+)',text,re.I)
    if m: return str(int(m.group(1))*int(m.group(2))),True
    m=re.search(r'(\d+)\s*(?:÷|/|divided by|ভাগ)\s*(\d+)',text,re.I)
    if m:
        d=int(m.group(2))
        if d: return str(int(m.group(1))//d),True
    # "N কে/টিকে M দিয়ে ভাগ" -> N//M ; "N থেকে M বিয়োগ" -> N-M
    m=re.search(r'(\d+)\s*(?:কে|টিকে|টি)?\s*(\d+)\s*(?:দিয়ে|দ্বারা)?\s*ভাগ',text)
    if m:
        d=int(m.group(2))
        if d: return str(int(m.group(1))//d),True
    m=re.search(r'(\d+)\s*থেকে\s*(\d+)\s*(?:বিয়োগ|বিয়োগ|কাটো|কেটে)',text)
    if m: return str(int(m.group(1))-int(m.group(2))),True
    m=re.search(r'(\d+)%\s*(?:off\s*)?(?:of\s*)?(\d+)',text,re.I) or re.search(r'(\d+)\s*টাকার\s*(\d+)%\s*ছাড়',text)
    if m:
        pct,base=int(m.group(1)),int(m.group(2))
        return f"{base} - {pct}% = {base - base*pct//100} (মোট {base*pct//100} ছাড়)",True
    # Bengali word problems (conservative, labeled deterministic):
    nums=[int(x) for x in re.findall(r'\d+',text)]
    # equal-share division: "syman vag" / "joner moddhe"
    if len(nums)>=2 and re.search(r'সমান\s*ভাগ|জনের\s*মধ্যে|প্রতি\s*জনে',text):
        d=nums[1]
        if d: return f"{nums[0]} ÷ {d} = {nums[0]//d}",True
    # give-away subtraction: sell/give/spend/lost markers, first minus rest
    if len(nums)>=2 and re.search(r'বিক্রি|দিল|খরচ|হারাল|উধার|বাকি|নষ্ট',text):
        rest=sum(nums[1:])
        return f"{nums[0]} - {rest} = {nums[0]-rest}",True
    return None,False

# ------------------------- fallback (language-aware) ---------------------
# REMOVED: Pure Neural Intelligence Enforcement prohibits fallback conversational answers
# Use only genuine neural generation from NexusAI Core models

_LANG_NORM={"english":"en","bengali":"bn","banglish":"banglish","mixed":"mixed","unknown":"en"}
def pick(d, lang):
    lang=_LANG_NORM.get(lang,"en")
    # try normalized key, then raw alternatives
    for k in (lang, {"en":"english","bn":"bengali"}.get(lang,lang)):
        if k in d: return d[k]
    return d.get("mixed") or d.get("english") or d.get("en") or next(iter(d.values()))

# ------------------------- central brain -------------------------------
class NexusBrain:
    """Central router: language → intent → model/tool → validated response.
    
    FOUR-CORE COLLABORATIVE MODE:
    - All four eligible cores participate in Auto Mode
    - Sequential execution for memory efficiency
    - Response evaluation and synthesis
    - Best-response selection from collaborative input
    """
    PRIMARY = "nexus-core-04"  # Core-04 has verified English capability
    FALLBACK_MODEL = "nexus-core-01"
    # intent -> specialist model (only used when registry validates+loads it)
    SPECIALISTS = {"MATH":"nexus-core-03","REASONING":"nexus-core-02","KNOWLEDGE":"nexus-core-04"}
    # Core-02 restored to collaborative mode with quality evaluation
    # Template leakage ("1. Boil water.") will be detected and downweighted
    DISABLED_MODELS = []  # No models disabled - all participate with quality evaluation
    # Neural-only mode: all cores participate
    NEURAL_ONLY_SPECIALISTS = {"MATH":"nexus-core-03","REASONING":"nexus-core-02","KNOWLEDGE":"nexus-core-04"}
    NEURAL_ONLY_ELIGIBLE = ["nexus-core-01","nexus-core-02","nexus-core-03","nexus-core-04"]
    # Four-core collaboration: ALL four models participate
    COLLABORATIVE_MODELS = ["nexus-core-01","nexus-core-02","nexus-core-03","nexus-core-04"]

    def __init__(self, registry=registry):
        self.reg=registry
        self._provenance=None
        self.collaborative_mode = True  # Enable four-core collaboration by default

    def _generate_neural(self, prompt, lang):
        """Try primary, then fallback model. Returns (text, prov, used_model)."""
        candidates = []
        for mid in (self.PRIMARY, self.FALLBACK_MODEL):
            try:
                txt,prov=self.reg.generate(mid,prompt,max_new_tokens=64,
                                           temperature=0.8,do_sample=True)
                if txt and len(txt.strip())>=3 and not self._is_degenerate(txt):
                    candidates.append((txt,prov,mid))
            except Exception as e:
                print(f"[Brain] model {mid} failed: {e}")
                continue
        
        # Select best candidate (simple heuristic: longest coherent response)
        if candidates:
            # Sort by length (longer response likely more complete)
            candidates.sort(key=lambda x: len(x[0]), reverse=True)
            return candidates[0]
        return None,None,None

    def _try_model(self, mid, prompt):
        """Single neural attempt via registry. Returns (text,prov) or (None,None)."""
        try:
            txt,prov=self.reg.generate(mid,prompt,max_new_tokens=96,
                                       temperature=0.7,do_sample=True)
            # PURE NEURAL ENFORCEMENT: Return raw generation even if degenerate
            # Validation happens in main.py safety guard
            if txt and len(txt.strip())>=3 and not self._is_template_leak(txt):
                return txt,prov
        except Exception as e:
            print(f"[Brain] model {mid} failed: {e}")
        return None,None

    def _try_specialist(self, intent, message):
        """Route to task specialist if registered+loadable. Returns
        (text,prov,mid) or (None,None,None). Never substitutes silently."""
        mid=self.SPECIALISTS.get(intent)
        if not mid: return None,None,None
        # Skip disabled models
        if mid in self.DISABLED_MODELS:
            print(f"[Brain] Skipping disabled specialist model: {mid}")
            return None,None,None
        if not self.reg.get(mid): return None,None,None
        try:
            ok,_=self.reg.validate(mid)
        except Exception:
            return None,None,None
        if not ok: return None,None,None
        try:
            txt,prov=self.reg.generate(mid,message,max_new_tokens=64,
                                       temperature=0.3,do_sample=False)
            # PURE NEURAL ENFORCEMENT: Return raw generation even if degenerate
            # Validation happens in main.py safety guard
            if txt and len(txt.strip())>=3 and not self._is_template_leak(txt):
                return txt,prov,mid
        except Exception as e:
            print(f"[Brain] specialist {mid} failed: {e}")
        return None,None,None

    @staticmethod
    def _is_degenerate(txt):
        """Reject empty/repetitive/special-token garbage."""
        t=txt.strip()
        if not t or len(t)<3: return True
        if set(t)<=set(" \n<|>"): return True
        words=t.split()
        if len(words)>=8 and len(set(words))/len(words)<0.3: return True  # heavy repetition
        if "<unk>" in t or "<0x" in t: return True
        return False

    # Reproducible training-template leakage (Core-02 verification found this).
    # Rejecting the output keeps the router aligned with the verifier without
    # disabling the model or fabricating a replacement answer.
    _TEMPLATE_LEAK_RE = re.compile(
        r"(\d+\.\s*Boil water|\d+\.\s*Add tea|\d+\.\s*Add sugar|"
        r"\d+\.\s*Stir well|\d+\.\s*Serve hot)", re.I)

    @classmethod
    def _is_template_leak(cls, txt):
        return bool(cls._TEMPLATE_LEAK_RE.search(txt or ""))

    @staticmethod
    def _evaluate_response_quality(text: str, input_question: str, input_lang: str) -> dict:
        """
        Evaluate response quality for collaborative selection.
        Returns score (0-100) and quality flags with multi-dimensional evaluation.
        
        Quality dimensions:
        A. Language correctness
        B. Relevance to the user's request
        C. Semantic coherence
        D. Reasoning consistency
        E. Factual support (limited - models have limited knowledge)
        F. Repetition and template leakage
        G. Instruction compliance
        H. Candidate usefulness
        """
        t = text.strip()
        if not t:
            return {"score": 0, "flags": ["empty"], "quality": "failed", "dimensions": {}}
        
        score = 50  # Base score
        flags = []
        dimensions = {}
        
        # A. Language correctness
        has_bengali = bool(BENGALI_SCRIPT.search(t))
        has_english = bool(re.search(r"[A-Za-z]", t))
        lang_match = False
        
        if input_lang == "bengali" and has_bengali and not has_english:
            lang_match = True
            score += 15
            dimensions["language_correctness"] = "perfect"
        elif input_lang == "english" and has_english and not has_bengali:
            lang_match = True
            score += 15
            dimensions["language_correctness"] = "perfect"
        elif input_lang == "bengali" and has_bengali:
            lang_match = True
            score += 10
            dimensions["language_correctness"] = "mixed_acceptable"
        elif input_lang == "english" and has_english:
            lang_match = True
            score += 10
            dimensions["language_correctness"] = "mixed_acceptable"
        else:
            score -= 10
            dimensions["language_correctness"] = "mismatch"
            flags.append("language_mismatch")
        
        # B. Relevance to user's request (shared vocabulary)
        input_words = set(re.findall(r'[A-Za-z]+', input_question.lower()))
        response_words = set(re.findall(r'[A-Za-z]+', t.lower()))
        if input_words and response_words:
            overlap = len(input_words & response_words) / len(input_words)
            if overlap > 0.2:
                score += overlap * 10
                dimensions["relevance"] = f"high_{overlap:.2f}"
            else:
                dimensions["relevance"] = f"low_{overlap:.2f}"
                flags.append("low_relevance")
        
        # C. Semantic coherence (vocabulary diversity)
        words = t.split()
        if len(words) > 0:
            diversity = len(set(words)) / len(words)
            diversity_score = diversity * 15
            score += diversity_score
            dimensions["coherence"] = f"diversity_{diversity:.2f}"
            if diversity < 0.3:
                flags.append("low_diversity")
        
        # D. Reasoning consistency (detect contradiction markers)
        contradiction_markers = ["but however", "although but", "however but", "but although"]
        if any(marker in t.lower() for marker in contradiction_markers):
            score -= 5
            dimensions["reasoning_consistency"] = "potential_contradiction"
            flags.append("contradiction_marker")
        else:
            dimensions["reasoning_consistency"] = "acceptable"
        
        # E. Factual support (limited - we can't verify facts without external knowledge)
        # Skip factual verification - models have limited knowledge bases
        dimensions["factual_support"] = "not_verified"
        
        # F. Repetition and template leakage
        template_patterns = [
            r"\d+\.\s*Boil water",
            r"\d+\.\s*Add tea",
            r"\d+\.\s*Add sugar",
            r"\d+\.\s*Stir well",
            r"\d+\.\s*Serve hot"
        ]
        for pattern in template_patterns:
            if re.search(pattern, t, re.IGNORECASE):
                score -= 40  # Heavy penalty for template leakage
                flags.append("template_leakage")
                dimensions["template_leakage"] = "detected"
                break
        else:
            dimensions["template_leakage"] = "not_detected"
        
        # Numbered list detection for non-math questions
        if re.match(r"^\d+\.", t) and not re.search(r"[+\-*/]", input_question):
            score -= 15
            flags.append("numbered_list")
            dimensions["numbered_list"] = "detected"
        else:
            dimensions["numbered_list"] = "not_detected"
        
        # Repetition detection
        if len(words) >= 8 and len(set(words)) / len(words) < 0.3:
            score -= 20
            flags.append("high_repetition")
            dimensions["repetition"] = "high"
        else:
            dimensions["repetition"] = "acceptable"
        
        # G. Instruction compliance (response length appropriateness)
        length_score = min(len(t) / 100, 1) * 10
        score += length_score
        dimensions["instruction_compliance"] = f"length_{len(t)}"
        
        # H. Candidate usefulness (is the response substantive?)
        if len(t) < 10:
            score -= 10
            flags.append("too_short")
            dimensions["usefulness"] = "low"
        elif len(t) > 200:
            score += 5
            dimensions["usefulness"] = "substantive"
        else:
            dimensions["usefulness"] = "moderate"
        
        # Clamp score to 0-100
        score = max(0, min(100, score))
        
        # Quality classification
        if score >= 70:
            quality = "good"
        elif score >= 40:
            quality = "acceptable"
        elif score >= 20:
            quality = "poor"
        else:
            quality = "failed"
        
        return {"score": score, "flags": flags, "quality": quality, "dimensions": dimensions}

    def respond(self, message: str, conversation_history=None, neural_only=False, model_id=None):
        """Full pipeline with four-core collaborative intelligence.
        Returns dict with response + full provenance.
        neural_only=True bypasses ALL deterministic handlers (test mode only).
        model_id: explicit model selection for testing."""
        t0=time.time()
        dl=detect_language_v2(message); lang=dl["lang"]
        intent=classify_intent_v2(message, lang)

        # Language continuity: check previous messages for language context
        previous_lang = None
        if conversation_history:
            for h in conversation_history[-3:]:
                if isinstance(h, dict):
                    # Handle both 'content' and 'text' fields
                    prev_content = h.get("content") or h.get("text", "")
                    if prev_content:
                        prev_lang = detect_language_v2(prev_content)["lang"]
                        if prev_lang in ("bengali", "english", "banglish"):
                            previous_lang = prev_lang
                            break

        # If current language is unknown but previous language is known, use previous
        if lang == "unknown" and previous_lang:
            lang = previous_lang
            dl["lang"] = lang
            dl["reason"] = f"continuity_from_previous_{previous_lang}"
            dl["confidence"] = 0.7

        trace={"language":lang,"lang_conf":dl["confidence"],"lang_reason":dl["reason"],
               "intent":intent,"model_used":None,"route":None,"tool":None,
               "neural_ran":False,"fallback":False,"neural_only":bool(neural_only),
               "requested_model":model_id,"collaborative_mode":self.collaborative_mode,
               "previous_language":previous_lang,"language_continuity":previous_lang is not None}

        # Build prompt with conversation history
        prompt=message
        if conversation_history:
            ctx=" ".join(h.get("content","") for h in conversation_history[-3:] if isinstance(h,dict))
            if ctx: prompt=ctx+" "+message

        # If explicit model_id is provided, use it directly (skip collaboration)
        if model_id:
            txt,prov=self._try_model(model_id,prompt)
            trace["neural_ran"]=True
            if txt:
                trace["model_used"]=model_id; trace["route"]=f"neural:{model_id}"
                trace["provenance"]=prov
                return {"response":txt,"trace":trace,"latency_ms":round((time.time()-t0)*1000,1)}
            trace["route"]="neural_failed"
            return {"response":txt or "","trace":trace,"latency_ms":round((time.time()-t0)*1000,1),
                    "error":{"code":"MODEL_GENERATION_FAILED","detail":"Single model failed"}}

        # FOUR-CORE COLLABORATIVE MODE: All eligible models participate
        if self.collaborative_mode and neural_only:
            trace["collaborative_mode"]=True
            trace["requested_models"]=self.COLLABORATIVE_MODELS
            responses=[]
            candidates=self.COLLABORATIVE_MODELS
            
            for mid in candidates:
                try:
                    ok,_=self.reg.validate(mid)
                except Exception as e:
                    ok=False
                    trace[f"validation_{mid}"] = f"failed: {str(e)}"
                if not ok:
                    responses.append({"model":mid,"result":"validation_failed","text":None,"error":"validation_failed"})
                    continue
                try:
                    txt,prov=self._try_model(mid,prompt)
                    if txt:
                        responses.append({"model":mid,"result":"generated","text":txt,"provenance":prov})
                        trace["neural_ran"]=True
                        trace[f"execution_{mid}"] = "success"
                    else:
                        responses.append({"model":mid,"result":"generation_failed","text":None})
                        trace[f"execution_{mid}"] = "generation_failed"
                except Exception as e:
                    responses.append({"model":mid,"result":"error","text":None,"error":str(e)})
                    trace[f"execution_{mid}"] = f"error: {str(e)}"
            
            trace["responses"]=responses
            
            # Select best response from collaborative input with cross-model review
            if responses:
                # Filter to only successful generations
                successful=[r for r in responses if r["result"]=="generated" and r["text"]]
                if successful:
                    # Evaluate quality of each response with multi-dimensional analysis
                    for r in successful:
                        quality_eval = self._evaluate_response_quality(r["text"], message, lang)
                        r["quality_score"] = quality_eval["score"]
                        r["quality_flags"] = quality_eval["flags"]
                        r["quality"] = quality_eval["quality"]
                        r["quality_dimensions"] = quality_eval["dimensions"]

                    # OBJECTIVE MATH VALIDATION: Use deterministic tool for arithmetic
                    # If the question is math, validate candidates against deterministic result
                    if intent == "MATH":
                        deterministic_answer, math_used = try_math_tool(message)
                        if math_used and deterministic_answer:
                            trace["deterministic_math_answer"] = deterministic_answer
                            trace["math_validation_type"] = "DETERMINISTIC_VALIDATION"

                            # Validate each candidate against deterministic answer
                            for r in successful:
                                # Check if candidate contains the correct answer
                                # Normalize Bengali digits to ASCII for comparison
                                candidate_normalized = _norm_bn_digits(r["text"])
                                answer_normalized = _norm_bn_digits(deterministic_answer)

                                # Extract numbers from candidate and check if correct answer is present
                                candidate_numbers = re.findall(r'\d+', candidate_normalized)
                                answer_numbers = re.findall(r'\d+', answer_normalized)

                                # If deterministic answer contains a number, check if candidate matches
                                if answer_numbers:
                                    if answer_numbers[0] in candidate_numbers:
                                        r["math_validation"] = "VERIFIED_CORRECT"
                                        r["math_validation_type"] = "DETERMINISTIC_VALIDATION"
                                    else:
                                        r["math_validation"] = "VERIFIED_INCORRECT"
                                        r["math_validation_type"] = "DETERMINISTIC_VALIDATION"
                                        # Heavily penalize incorrect math answers
                                        r["quality_score"] = max(0, r["quality_score"] - 50)
                                        r["quality_flags"].append("math_incorrect")
                                        r["quality"] = "failed"
                                else:
                                    r["math_validation"] = "NO_NUMERIC_ANSWER"
                                    r["math_validation_type"] = "DETERMINISTIC_VALIDATION"
                                    r["quality_flags"].append("no_numeric_answer")
                                    r["quality_score"] = max(0, r["quality_score"] - 20)
                    
                    # HEURISTIC EVALUATION: Consensus-based quality score comparison
                    # NOT genuine neural peer review - models do not actually read each other's outputs
                    # Genuine neural review would require prompt engineering each model to critique others
                    # Current implementation: heuristic quality score comparison
                    review_results = []
                    for r in successful:
                        reviewer_model = r["model"]
                        candidate_text = r["text"]

                        # Heuristic: if other models have similar quality scores, consensus is high
                        other_responses = [or_r for or_r in successful if or_r["model"] != reviewer_model]

                        other_scores = [or_r.get("quality_score", 0) for or_r in other_responses]
                        if other_scores:
                            avg_other_score = sum(other_scores) / len(other_scores)
                            score_diff = abs(r["quality_score"] - avg_other_score)

                            if score_diff < 10:
                                consensus = "high"
                            elif score_diff < 20:
                                consensus = "moderate"
                            else:
                                consensus = "low"

                            review_results.append({
                                "reviewed_model": reviewer_model,
                                "consensus_score": avg_other_score,
                                "consensus_level": consensus,
                                "review_type": "HEURISTIC_EVALUATION",
                                "review_status": "consensus_based_quality_comparison"
                            })

                    trace["cross_model_review"] = review_results
                    trace["review_type"] = "HEURISTIC_EVALUATION"
                    
                    # Language-aware response selection with quality scoring
                    bengali_responses=[r for r in successful if BENGALI_SCRIPT.search(r["text"])]
                    english_responses=[r for r in successful if re.search(r'[A-Za-z]', r["text"])]
                    
                    candidates = None
                    if lang=="bengali" and bengali_responses:
                        candidates = bengali_responses
                        trace["selection_pool"] = "bengali"
                    elif lang=="english" and english_responses:
                        candidates = english_responses
                        trace["selection_pool"] = "english"
                    elif lang=="banglish" and english_responses:
                        candidates = english_responses
                        trace["selection_pool"] = "english_for_banglish"
                    else:
                        candidates = successful
                        trace["selection_pool"] = "all"
                    
                    # Select best response by quality score
                    # For math questions, prefer candidates that passed deterministic validation
                    if intent == "MATH" and trace.get("deterministic_math_answer"):
                        # Filter to candidates that are math-verified correct
                        math_correct = [r for r in candidates if r.get("math_validation") == "VERIFIED_CORRECT"]
                        if math_correct:
                            # Select the best among math-correct candidates
                            best = max(math_correct, key=lambda x: x.get("quality_score", 0))
                            trace["selection_strategy"] = "math_correct_preference"
                        else:
                            # No candidate passed math validation, select best available
                            best = max(candidates, key=lambda x: x.get("quality_score", 0))
                            trace["selection_strategy"] = "best_available_no_math_correct"
                    else:
                        # Non-math questions: select by quality score
                        best = max(candidates, key=lambda x: x.get("quality_score", 0))
                        trace["selection_strategy"] = "quality_score"
                    
                    trace["model_used"]=best["model"]
                    trace["route"]=f"collaborative:{best['model']}"
                    trace["provenance"]=best.get("provenance")
                    trace["selected_from"]=len(successful)
                    trace["selection_criteria"]=f"quality_score:{best['quality_score']}"
                    trace["selected_quality"]=best["quality"]
                    trace["selected_flags"]=best.get("quality_flags", [])
                    
                    # Log all response qualities for transparency with dimensions
                    trace["response_qualities"] = [
                        {"model": r["model"], "score": r.get("quality_score", 0), 
                         "quality": r.get("quality", "unknown"), "flags": r.get("quality_flags", []),
                         "dimensions": r.get("quality_dimensions", {})}
                        for r in successful
                    ]
                    
                    return {"response":best["text"],"trace":trace,"latency_ms":round((time.time()-t0)*1000,1)}
            
            # If all models failed, return honest error
            trace["route"]="collaborative_failed"
            return {"response":"","trace":trace,"latency_ms":round((time.time()-t0)*1000,1),
                    "error":{"code":"COLLABORATIVE_FAILED","detail":"All models failed",
                             "responses":responses}}

        # OBJECTIVE CALCULATION TOOLS (permitted for factual computation)
        if intent=="MATH":
            ans,used=try_math_tool(message)
            if used:
                trace["route"]="tool:deterministic_math"
                trace["tool"]="math"
                trace["model_used"]="none(tool)"
                suffix={"bengali":" (নির্ণায়ক ক্যালকুলেটর)","english":" (deterministic calculator)",
                        "banglish":" (deterministic calculator)","mixed":" (calculator)"}
                return {"response":f"{ans}{pick(suffix,lang)}","trace":trace,
                        "latency_ms":round((time.time()-t0)*1000,1)}
            # If tool cannot parse, try neural math specialist
            stxt,sprov,smid=self._try_specialist("MATH",message)
            if stxt:
                trace["neural_ran"]=True; trace["model_used"]=smid
                trace["route"]=f"neural:{smid}"; trace["provenance"]=sprov
                return {"response":stxt,"trace":trace,
                        "latency_ms":round((time.time()-t0)*1000,1)}

        # Specialist neural path (reasoning/knowledge)
        if not model_id:
            stxt,sprov,smid=self._try_specialist(intent,message)
            if stxt:
                trace["neural_ran"]=True; trace["model_used"]=smid
                trace["route"]=f"neural:{smid}"; trace["provenance"]=sprov
                return {"response":stxt,"trace":trace,
                        "latency_ms":round((time.time()-t0)*1000,1)}

        # Default primary/fallback routing (non-collaborative)
        txt,prov,mid=self._generate_neural(prompt,lang)
        trace["neural_ran"]=True
        if txt:
            trace["model_used"]=mid; trace["route"]=f"neural:{mid}"
            trace["provenance"]=prov
            return {"response":txt,"trace":trace,"latency_ms":round((time.time()-t0)*1000,1)}
        
        # NEURAL GENERATION FAILED: Return honest error, not empty response
        trace["route"]="neural_failed"
        return {"response":"","trace":trace,"latency_ms":round((time.time()-t0)*1000,1),
                "error":{"code":"GENERATION_ERROR",
                         "detail":"No NexusAI Core model generated an acceptable response",
                         "message":"I apologize, but I cannot provide a valid response using my current trained models."}}

brain = NexusBrain()

# Export ModelRouter as alias to NexusBrain for compatibility
# This provides the expected import path used by tests and other code
ModelRouter = NexusBrain
