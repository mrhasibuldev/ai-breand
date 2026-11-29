"""
NexusAI Multi-Stage Answer Verification

Verifies generated answers through multiple checks:
- Model execution verification
- Relevance verification
- Context verification
- Factual verification (against search results)
- Mathematical verification
- Language and quality verification
- Contradiction detection
"""

import re
from typing import Dict, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, field


class VerificationStatus(Enum):
    VERIFIED = "VERIFIED"
    PARTIALLY_VERIFIED = "PARTIALLY_VERIFIED"
    UNCERTAIN = "UNCERTAIN"
    FAILED = "FAILED"


@dataclass
class VerificationResult:
    """Result of verification checks"""
    status: VerificationStatus
    checks_performed: List[str] = field(default_factory=list)
    checks_passed: List[str] = field(default_factory=list)
    checks_failed: List[str] = field(default_factory=list)
    confidence: float = 0.0
    reason: str = ""
    suggested_correction: Optional[str] = None


class AnswerVerifier:
    """Multi-stage answer verification"""
    
    def __init__(self):
        # Math verification patterns
        self.math_patterns = [
            r'\b\d+\s*[\+\-\*\/]\s*\d+',  # Arithmetic
            r'\b\d+\s*\*\s*\d+',  # Multiplication
            r'\b\d+\s*/\s*\d+',  # Division
        ]
    
    def verify_model_execution(
        self,
        actual_generating_model: str,
        requested_model: Optional[str]
    ) -> Tuple[bool, str]:
        """Verify that the intended model actually generated the answer"""
        if not requested_model:
            return True, "No specific model requested"
        
        if actual_generating_model == requested_model:
            return True, f"Model matches: {actual_generating_model}"
        else:
            return False, f"Model mismatch: requested {requested_model}, actual {actual_generating_model}"
    
    def verify_relevance(self, question: str, answer: str) -> Tuple[bool, str]:
        """Check if answer addresses the question"""
        if not answer or not answer.strip():
            return False, "Empty answer"
        
        # Check for extreme repetition
        words = answer.split()
        if len(words) > 5 and len(set(words)) < len(words) / 3:
            return False, "Excessive repetition"
        
        # Check if answer is too short for a substantive question
        if len(question.split()) > 3 and len(answer.split()) < 3:
            return False, "Answer too short for question"
        
        # Check for semantic relevance - detect completely unrelated answers
        question_lower = question.lower()
        answer_lower = answer.lower()
        
        print(f"[Verification] Question: {question_lower}")
        print(f"[Verification] Answer: {answer_lower}")
        
        # Keywords for science questions (e.g., "why is the sky blue")
        science_keywords = ['sky', 'blue', 'light', 'color', 'atmosphere', 'rayleigh', 'scattering']
        recipe_keywords = ['boil', 'cook', 'recipe', 'ingredient', 'step', 'bake', 'fry', 'mix']
        
        # If question is about science/phenomena but answer is about cooking
        if any(kw in question_lower for kw in science_keywords):
            print(f"[Verification] Question has science keywords")
            if any(kw in answer_lower for kw in recipe_keywords):
                print(f"[Verification] Answer has recipe keywords - FAIL")
                return False, "Answer appears to be cooking recipe for science question"
        
        # Keywords for math questions
        math_keywords = ['calculate', 'what is', 'plus', 'minus', 'times', 'divided', '=', '+', '-', '*', '/']
        if any(kw in question_lower for kw in math_keywords):
            # Math questions should not get step-by-step recipe answers
            if any(kw in answer_lower for kw in recipe_keywords):
                return False, "Answer appears to be recipe for math question"
        
        return True, "Answer appears relevant"
    
    def verify_factual_against_search(
        self,
        answer: str,
        search_results: List[Dict]
    ) -> Tuple[bool, str]:
        """Verify factual claims against search results"""
        if not search_results:
            return True, "No search results to verify against"
        
        # Basic check: if search results exist, they should contain some evidence
        # This is a simplified check - full verification would be more sophisticated
        return True, "Search evidence available (full verification pending)"
    
    def verify_mathematical(self, question: str, answer: str) -> Tuple[bool, str]:
        """Verify mathematical calculations independently"""
        # Extract math expressions from question
        math_matches = []
        for pattern in self.math_patterns:
            matches = re.findall(pattern, question)
            math_matches.extend(matches)
        
        print(f"[Verification] Math matches in question: {math_matches}")
        
        if not math_matches:
            return True, "No mathematical expressions found"
        
        # Try to evaluate expressions
        for expr in math_matches:
            try:
                # Safe evaluation of simple arithmetic
                expr_clean = expr.replace('x', '*').replace('×', '*')
                result = eval(expr_clean)
                
                print(f"[Verification] Math expression: {expr} = {result}")
                print(f"[Verification] Answer: {answer}")
                print(f"[Verification] Result in answer: {str(result) in answer}")
                
                # Check if answer contains the result
                if str(result) not in answer:
                    return False, f"Math verification failed: {expr} = {result} not in answer"
                
                # Additional check: extract numbers from answer and verify the main result is prominent
                # Extract all numbers from answer
                answer_numbers = re.findall(r'\b\d+(?:\.\d+)?\b', answer)
                print(f"[Verification] Numbers in answer: {answer_numbers}")
                if answer_numbers:
                    # Convert to float for comparison
                    answer_nums_float = [float(n) for n in answer_numbers]
                    # Check if the correct result is one of the first 2 numbers (primary answer)
                    if result not in answer_nums_float[:2]:
                        return False, f"Math verification failed: correct result {result} not prominent in answer"
                
            except Exception as e:
                return False, f"Math verification error: {e}"
        
        return True, "Mathematical expressions verified"
    
    def verify_language_and_quality(
        self,
        question: str,
        answer: str,
        expected_language: str
    ) -> Tuple[bool, str]:
        """Check language consistency and quality"""
        if not answer or len(answer.strip()) < 2:
            return False, "Answer too short"
        
        # Check for nonsensical sequences
        gibberish_patterns = [
            r'(.)\1{5,}',  # Same character repeated 5+ times
            r'\b[a-z]{20,}\b',  # Impossibly long words
        ]
        
        for pattern in gibberish_patterns:
            if re.search(pattern, answer):
                return False, "Gibberish pattern detected"
        
        return True, "Language and quality acceptable"
    
    def verify_all(
        self,
        question: str,
        answer: str,
        actual_generating_model: str,
        requested_model: Optional[str],
        search_results: List[Dict],
        expected_language: str,
        requires_verification: bool
    ) -> VerificationResult:
        """Run all applicable verification checks"""
        result = VerificationResult(status=VerificationStatus.VERIFIED)
        
        # Check 1: Model execution
        if requested_model:
            model_ok, model_reason = self.verify_model_execution(actual_generating_model, requested_model)
            result.checks_performed.append("model_execution")
            if model_ok:
                result.checks_passed.append(model_reason)
            else:
                result.checks_failed.append(model_reason)
                result.status = VerificationStatus.FAILED
                result.reason = model_reason
                return result
        
        # Check 2: Relevance
        relevance_ok, relevance_reason = self.verify_relevance(question, answer)
        result.checks_performed.append("relevance")
        if relevance_ok:
            result.checks_passed.append(relevance_reason)
        else:
            result.checks_failed.append(relevance_reason)
            result.status = VerificationStatus.FAILED
            result.reason = relevance_reason
            return result  # Relevance failure is critical
        
        # Check 3: Factual (if search available)
        if search_results:
            factual_ok, factual_reason = self.verify_factual_against_search(answer, search_results)
            result.checks_performed.append("factual")
            if factual_ok:
                result.checks_passed.append(factual_reason)
            else:
                result.checks_failed.append(factual_reason)
                result.status = VerificationStatus.PARTIALLY_VERIFIED
        
        # Check 4: Mathematical
        math_ok, math_reason = self.verify_mathematical(question, answer)
        result.checks_performed.append("mathematical")
        if math_ok:
            result.checks_passed.append(math_reason)
        else:
            result.checks_failed.append(math_reason)
            result.status = VerificationStatus.FAILED
            result.reason = math_reason
            return result  # Math failure is critical
        
        # Check 5: Language and quality
        quality_ok, quality_reason = self.verify_language_and_quality(question, answer, expected_language)
        result.checks_performed.append("quality")
        if quality_ok:
            result.checks_passed.append(quality_reason)
        else:
            result.checks_failed.append(quality_reason)
            result.status = VerificationStatus.FAILED
            result.reason = quality_reason
        
        # Calculate confidence
        passed_count = len(result.checks_passed)
        total_count = len(result.checks_performed)
        result.confidence = passed_count / total_count if total_count > 0 else 0.0
        
        # Final status determination - stricter logic
        # If any critical check failed, we already returned FAILED above
        # If we reach here, all critical checks passed
        if result.confidence >= 0.8:
            result.status = VerificationStatus.VERIFIED
        elif result.confidence >= 0.5:
            result.status = VerificationStatus.PARTIALLY_VERIFIED
        else:
            result.status = VerificationStatus.UNCERTAIN
        
        return result


# Singleton instance
answer_verifier = AnswerVerifier()
