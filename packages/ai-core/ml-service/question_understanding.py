"""
NexusAI Question Understanding Engine

Analyzes user questions to determine:
- Language (Bengali, English, Banglish, mixed)
- Intent
- Question category
- Required knowledge
- Context requirements
- Calculation requirements
- Information freshness requirements
- Internal knowledge sufficiency
- Multi-model participation needs
- Verification needs
- Ambiguity and clarification needs
"""

import re
from typing import Dict, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, field


class Language(Enum):
    ENGLISH = "english"
    BENGALI = "bengali"
    BANGLISH = "banglish"
    MIXED = "mixed"
    UNKNOWN = "unknown"


class Intent(Enum):
    GREETING = "greeting"
    FAREWELL = "farewell"
    IDENTITY_QUESTION = "identity_question"
    CAPABILITY_QUESTION = "capability_question"
    THANKS = "thanks"
    HELP_REQUEST = "help_request"
    CASUAL_CHECKIN = "casual_checkin"
    GENERAL_QUESTION = "general_question"
    MATHEMATICAL_QUESTION = "mathematical_question"
    REASONING_QUESTION = "reasoning_question"
    CURRENT_INFORMATION = "current_information"
    FACTUAL_QUESTION = "factual_question"
    AMBIGUOUS = "ambiguous"
    UNKNOWN = "unknown"


class QuestionCategory(Enum):
    GREETING = "greeting"
    IDENTITY = "identity"
    CAPABILITY = "capability"
    MATHEMATICS = "mathematics"
    REASONING = "reasoning"
    FACTUAL = "factual"
    OPINION = "opinion"
    INSTRUCTION = "instruction"
    CURRENT_EVENTS = "current_events"
    TECHNICAL = "technical"
    CREATIVE = "creative"
    AMBIGUOUS = "ambiguous"
    OTHER = "other"


@dataclass
class QuestionAnalysis:
    """Result of question understanding analysis"""
    # Language
    language: Language
    is_mixed: bool = False
    
    # Intent and category
    intent: Intent = Intent.UNKNOWN
    category: QuestionCategory = QuestionCategory.OTHER
    
    # Knowledge requirements
    requires_calculation: bool = False
    requires_current_information: bool = False
    internal_knowledge_sufficient: bool = True
    requires_search: bool = False
    
    # Context requirements
    requires_conversation_context: bool = False
    requires_multi_turn: bool = False
    
    # Model participation
    requires_multiple_models: bool = False
    suggested_primary_model: Optional[str] = None
    suggested_verification_models: List[str] = field(default_factory=list)
    
    # Verification
    requires_verification: bool = False
    verification_type: Optional[str] = None  # "factual", "mathematical", "reasoning"
    
    # Ambiguity
    is_ambiguous: bool = False
    ambiguity_reason: Optional[str] = None
    requires_clarification: bool = False
    
    # Confidence
    confidence: float = 1.0  # 0.0 to 1.0
    
    # Metadata
    detected_keywords: List[str] = field(default_factory=list)
    reasoning: str = ""


class QuestionUnderstandingEngine:
    """Analyzes user questions to determine processing requirements"""
    
    def __init__(self):
        # Bengali patterns
        self.bengali_chars = re.compile(r"[ঀ-৿]")
        self.bengali_greetings = ['হ্যালো', 'হাই', 'হেলো', 'আসসালামু', 'নমস্কার', 'শুভ', 'সকাল', 'দুপুর', 'সন্ধ্যা', 'কেমন আছ', 'কেমন আছো', 'কেমন আছেন']
        self.bengali_farewells = ['বিদায়', 'আবার', 'দেখা', 'যাচ্ছি', 'যাই']
        self.bengali_identity = ['নাম', 'কী', 'কি', 'তোমার', 'তোমার নাম']
        self.bengali_capability = ['করতে', 'পার', 'সক্ষম', 'সাহায্য', 'কী করতে পারো', 'কী করতে পারে']
        self.bengali_thanks = ['ধন্যবাদ', 'থ্যাংক', 'শুকরিয়া']
        self.bengali_help = ['সাহায্য', 'হেল্প', 'সাহায্য চাই', 'হেল্প চাই']
        self.bengali_casual = ['কেমন', 'কী খবর', 'কেমন চলছে', 'কী অবস্থা', 'কেমন আছ', 'কেমন আছো', 'কেমন আছেন']
        
        # English patterns
        self.english_greetings = ['hello', 'hi', 'hey', 'greetings', 'good morning', 'good afternoon', 'good evening']
        self.english_farewells = ['goodbye', 'bye', 'see you', 'farewell', 'take care']
        self.english_identity = ['your name', 'who are you', 'what are you', 'tell me about yourself']
        self.english_capability = ['can you', 'what can you do', 'help me', 'how can you help', 'capabilities']
        self.english_thanks = ['thank', 'thanks', 'appreciate']
        self.english_help = ['help', 'assist', 'support']
        self.english_casual = ['how are you', 'how do you do', 'what\'s up', 'how\'s it going']
        
        # Mathematical patterns
        self.math_patterns = [
            r'\b\d+\s*[\+\-\*\/\^]\s*\d+',  # Arithmetic expressions
            r'\bwhat\s+is\s+\d+\s*[\+\-\*\/]\s*\d+',  # "What is 2+2"
            r'\bcalculate\b',  # "calculate"
            r'\bcompute\b',  # "compute"
            r'\bmath\b',  # "math"
            r'\badd\b',  # "add"
            r'\bsubtract\b',  # "subtract"
            r'\bmultiply\b',  # "multiply"
            r'\bdivide\b',  # "divide"
            r'\bsum\b',  # "sum"
            r'\bdifference\b',  # "difference"
            r'\bproduct\b',  # "product"
            r'\bquotient\b',  # "quotient"
            r'\bpercentage\b',  # "percentage"
            r'\bpercent\b',  # "percent"
            r'\bsquare\b',  # "square"
            r'\bcube\b',  # "cube"
            r'\bsquare root\b',  # "square root"
        ]
        
        # Current information patterns
        self.current_info_patterns = [
            r'\bnow\b',  # "now"
            r'\btoday\b',  # "today"
            r'\bcurrent\b',  # "current"
            r'\blast\b',  # "last"
            r'\blatest\b',  # "latest"
            r'\brecent\b',  # "recent"
            r'\bnews\b',  # "news"
            r'\bweather\b',  # "weather"
            r'\bprice\b',  # "price"
            r'\bstock\b',  # "stock"
            r'\bbitcoin\b',  # "bitcoin"
            r'\bcrypto\b',  # "crypto"
            r'\bdate\b',  # "date"
            r'\btime\b',  # "time"
            r'\bwhat\s+is\s+happening\b',  # "what is happening"
            r'\bwhat\s+is\s+new\b',  # "what is new"
        ]
        
        # Reasoning patterns
        self.reasoning_patterns = [
            r'\bwhy\b',  # "why"
            r'\bhow\b',  # "how"
            r'\bexplain\b',  # "explain"
            r'\breason\b',  # "reason"
            r'\bbecause\b',  # "because"
            r'\bwhat\s+if\b',  # "what if"
            r'\bcompare\b',  # "compare"
            r'\bcontrast\b',  # "contrast"
            r'\banalyze\b',  # "analyze"
            r'\bevaluate\b',  # "evaluate"
            r'\bwhich\s+is\s+better\b',  # "which is better"
            r'\bshould\s+i\b',  # "should i"
            r'\bwould\s+you\b',  # "would you"
        ]
        
        # Ambiguity patterns
        self.ambiguity_patterns = [
            r'\bit\b',  # "it" without context
            r'\bthat\b',  # "that" without context
            r'\bthis\b',  # "this" without context
            r'\bthey\b',  # "they" without context
            r'\bhe\b',  # "he" without context
            r'\bshe\b',  # "she" without context
            r'\bthe\s+one\b',  # "the one"
            r'\bwhich\s+one\b',  # "which one"
        ]
    
    def detect_language(self, text: str) -> Tuple[Language, bool]:
        """Detect language and whether it's mixed"""
        if not text:
            return Language.UNKNOWN, False

        text_lower = text.lower()
        has_bengali = bool(self.bengali_chars.search(text))
        has_english = bool(re.search(r'[a-zA-Z]', text))

        # Bengali detection - more lenient for short queries
        if has_bengali:
            # If there's any Bengali script, classify as Bengali (even short queries)
            if has_english:
                return Language.MIXED, True
            return Language.BENGALI, False

        if has_english:
            # Check for Banglish (Bengali written in English)
            banglish_indicators = ['ki', 'kemon', 'tumi', 'ami', 'thnx', 'pls', 'kor', 'koro', 'kivabe', 'tomar', 'apni']
            if any(ind in text_lower for ind in banglish_indicators):
                return Language.BANGLISH, False
            return Language.ENGLISH, False
        else:
            return Language.UNKNOWN, False

    def detect_language_v2(self, text: str) -> Tuple[Language, bool]:
        """Primary detection using model_router's detection (more robust)"""
        try:
            from model_router import detect_language_v2 as router_detect
            result = router_detect(text)
            print(f"[QuestionUnderstanding] Router detection result: {result}")
            print(f"[QuestionUnderstanding] Text: {repr(text)}")
            lang_map = {
                "bengali": Language.BENGALI,
                "english": Language.ENGLISH,
                "banglish": Language.BANGLISH,
                "mixed": Language.MIXED,
                "unknown": Language.UNKNOWN
            }
            detected_lang = result.get("lang", "unknown")

            # If router says unknown but we have Bengali script, override
            if detected_lang == "unknown" and self.bengali_chars.search(text):
                print(f"[QuestionUnderstanding] Overriding unknown to Bengali (script detected)")
                return Language.BENGALI, False

            return lang_map.get(detected_lang, Language.UNKNOWN), detected_lang == "mixed"
        except Exception as e:
            print(f"[QuestionUnderstanding] Router detection failed: {e}, using fallback")
            return self.detect_language(text)
    
    def detect_intent(self, text: str, language: Language) -> Intent:
        """Detect user intent"""
        text_lower = text.lower()

        # Bengali patterns
        if language in (Language.BENGALI, Language.MIXED):
            if any(word in text for word in self.bengali_greetings):
                return Intent.GREETING
            elif any(word in text for word in self.bengali_farewells):
                return Intent.FAREWELL
            elif any(word in text for word in self.bengali_identity):
                return Intent.IDENTITY_QUESTION
            elif any(word in text for word in self.bengali_capability):
                return Intent.CAPABILITY_QUESTION
            elif any(word in text for word in self.bengali_thanks):
                return Intent.THANKS
            elif any(word in text for word in self.bengali_help):
                return Intent.HELP_REQUEST
            elif any(word in text for word in self.bengali_casual):
                return Intent.CASUAL_CHECKIN
            # Additional check for "কেমন আছ" variations
            if re.search(r'কেমন\s*আছ', text):
                return Intent.CASUAL_CHECKIN
        
        # English patterns
        if language in (Language.ENGLISH, Language.MIXED):
            if any(word in text_lower for word in self.english_greetings):
                return Intent.GREETING
            elif any(word in text_lower for word in self.english_farewells):
                return Intent.FAREWELL
            elif any(word in text_lower for word in self.english_identity):
                return Intent.IDENTITY_QUESTION
            elif any(word in text_lower for word in self.english_capability):
                return Intent.CAPABILITY_QUESTION
            elif any(word in text_lower for word in self.english_thanks):
                return Intent.THANKS
            elif any(word in text_lower for word in self.english_help):
                return Intent.HELP_REQUEST
            elif any(word in text_lower for word in self.english_casual):
                return Intent.CASUAL_CHECKIN
        
        # Mathematical
        if any(re.search(pattern, text_lower) for pattern in self.math_patterns):
            return Intent.MATHEMATICAL_QUESTION
        
        # Current information
        if any(re.search(pattern, text_lower) for pattern in self.current_info_patterns):
            return Intent.CURRENT_INFORMATION
        
        # Reasoning
        if any(re.search(pattern, text_lower) for pattern in self.reasoning_patterns):
            return Intent.REASONING_QUESTION
        
        return Intent.GENERAL_QUESTION
    
    def detect_category(self, intent: Intent, text: str) -> QuestionCategory:
        """Determine question category from intent and text"""
        if intent == Intent.GREETING:
            return QuestionCategory.GREETING
        elif intent == Intent.IDENTITY_QUESTION:
            return QuestionCategory.IDENTITY
        elif intent == Intent.CAPABILITY_QUESTION:
            return QuestionCategory.CAPABILITY
        elif intent == Intent.MATHEMATICAL_QUESTION:
            return QuestionCategory.MATHEMATICS
        elif intent == Intent.REASONING_QUESTION:
            return QuestionCategory.REASONING
        elif intent == Intent.CURRENT_INFORMATION:
            return QuestionCategory.CURRENT_EVENTS
        elif intent == Intent.GENERAL_QUESTION:
            # Try to categorize further
            text_lower = text.lower()
            if any(word in text_lower for word in ['opinion', 'think', 'believe', 'feel']):
                return QuestionCategory.OPINION
            elif any(word in text_lower for word in ['write', 'create', 'generate', 'story', 'poem']):
                return QuestionCategory.CREATIVE
            elif any(word in text_lower for word in ['code', 'programming', 'function', 'algorithm']):
                return QuestionCategory.TECHNICAL
            else:
                return QuestionCategory.FACTUAL
        
        return QuestionCategory.OTHER
    
    def check_calculation_required(self, text: str, intent: Intent) -> bool:
        """Check if calculation is required"""
        if intent == Intent.MATHEMATICAL_QUESTION:
            return True
        text_lower = text.lower()
        return any(re.search(pattern, text_lower) for pattern in self.math_patterns)
    
    def check_current_information_required(self, text: str, intent: Intent) -> bool:
        """Check if current/updated information is required"""
        if intent == Intent.CURRENT_INFORMATION:
            return True
        text_lower = text.lower()
        return any(re.search(pattern, text_lower) for pattern in self.current_info_patterns)
    
    def check_ambiguity(self, text: str, has_context: bool) -> Tuple[bool, Optional[str]]:
        """Check if question is ambiguous"""
        text_lower = text.lower()
        
        # Pronouns without context
        if not has_context:
            pronouns = ['it', 'that', 'this', 'they', 'he', 'she', 'one']
            for pronoun in pronouns:
                if re.search(rf'\b{pronoun}\b', text_lower):
                    return True, f"Pronoun '{pronoun}' used without context"
        
        # Short questions without specificity
        if len(text.strip().split()) < 3 and not any(
            word in text_lower for word in ['hello', 'hi', 'hey', 'what', 'why', 'how']
        ):
            return True, "Question too short and lacks specificity"
        
        return False, None
    
    def suggest_model_selection(self, analysis: QuestionAnalysis) -> None:
        """Suggest appropriate model(s) based on analysis"""
        # Mathematical questions: prefer Core-03 (math specialist)
        if analysis.category == QuestionCategory.MATHEMATICS:
            analysis.suggested_primary_model = "nexus-core-03"
            analysis.requires_verification = True
            analysis.verification_type = "mathematical"
            analysis.suggested_verification_models = []

        # Reasoning questions: prefer Core-02 (reasoning specialist)
        elif analysis.category == QuestionCategory.REASONING:
            analysis.suggested_primary_model = "nexus-core-02"
            analysis.requires_verification = True
            analysis.verification_type = "reasoning"
            analysis.suggested_verification_models = ["nexus-core-03"]  # Cross-check with math model if applicable

        # Current information: prefer Core-04 (knowledge specialist) with search
        elif analysis.category == QuestionCategory.CURRENT_EVENTS:
            analysis.suggested_primary_model = "nexus-core-04"
            analysis.requires_search = True
            analysis.requires_verification = True
            analysis.verification_type = "factual"
            analysis.suggested_verification_models = ["nexus-core-02"]

        # Factual questions: prefer Core-04 (knowledge specialist)
        elif analysis.category == QuestionCategory.FACTUAL:
            analysis.suggested_primary_model = "nexus-core-04"
            analysis.requires_verification = True
            analysis.verification_type = "factual"

        # Simple greetings/identity: any model is fine, use Core-01
        elif analysis.category in (QuestionCategory.GREETING, QuestionCategory.IDENTITY, QuestionCategory.CAPABILITY):
            analysis.suggested_primary_model = "nexus-core-01"
            analysis.requires_verification = False

        # Bengali casual check-in: prefer Core-02 (better Bengali training)
        elif analysis.category == QuestionCategory.OTHER and analysis.language in (Language.BENGALI, Language.MIXED):
            analysis.suggested_primary_model = "nexus-core-02"
            analysis.requires_verification = False

        # Default: use Core-01
        else:
            analysis.suggested_primary_model = "nexus-core-01"
            analysis.requires_verification = analysis.category == QuestionCategory.REASONING
    
    def analyze(self, question: str, conversation_history: Optional[List[Dict]] = None) -> QuestionAnalysis:
        """Perform complete question analysis"""
        analysis = QuestionAnalysis(
            language=Language.UNKNOWN,
            confidence=0.0
        )

        # Language detection - use more robust v2 detection
        language, is_mixed = self.detect_language_v2(question)
        analysis.language = language
        analysis.is_mixed = is_mixed
        
        # Intent detection
        intent = self.detect_intent(question, language)
        analysis.intent = intent
        
        # Category detection
        category = self.detect_category(intent, question)
        analysis.category = category
        
        # Check calculation requirement
        analysis.requires_calculation = self.check_calculation_required(question, intent)
        
        # Check current information requirement
        requires_current = self.check_current_information_required(question, intent)
        analysis.requires_current_information = requires_current
        analysis.requires_search = requires_current
        
        # Check ambiguity
        has_context = bool(conversation_history and len(conversation_history) > 0)
        is_ambiguous, ambiguity_reason = self.check_ambiguity(question, has_context)
        analysis.is_ambiguous = is_ambiguous
        analysis.ambiguity_reason = ambiguity_reason
        analysis.requires_clarification = is_ambiguous
        
        # Context requirements
        analysis.requires_conversation_context = has_context and is_ambiguous
        analysis.requires_multi_turn = has_context
        
        # Internal knowledge sufficiency
        if requires_current:
            analysis.internal_knowledge_sufficient = False
            analysis.requires_search = True
        
        # Suggest model selection
        self.suggest_model_selection(analysis)
        
        # Set confidence based on ambiguity
        if is_ambiguous:
            analysis.confidence = 0.5
        else:
            analysis.confidence = 0.9
        
        # Build reasoning
        reasoning_parts = []
        reasoning_parts.append(f"Language: {language.value}")
        reasoning_parts.append(f"Intent: {intent.value}")
        reasoning_parts.append(f"Category: {category.value}")
        if analysis.requires_calculation:
            reasoning_parts.append("Requires calculation")
        if analysis.requires_search:
            reasoning_parts.append("Requires current information/search")
        if is_ambiguous:
            reasoning_parts.append(f"Ambiguous: {ambiguity_reason}")
        reasoning_parts.append(f"Suggested model: {analysis.suggested_primary_model}")
        analysis.reasoning = "; ".join(reasoning_parts)
        
        return analysis


# Singleton instance
question_engine = QuestionUnderstandingEngine()
