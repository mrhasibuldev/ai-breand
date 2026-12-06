#!/usr/bin/env python3
"""
NexusAI Model Evaluation Benchmark
Reproducible benchmark for all registered models
"""
import os
import sys
import io
import json
import time
from collections import Counter

# Set UTF-8 output for Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (AI_CORE, os.path.join(AI_CORE, "models")):
    if p not in sys.path:
        sys.path.insert(0, p)

from model_registry import registry
from model_router import detect_language_v2

# Benchmark prompts
BENCHMARK_PROMPTS = {
    "bengali_conversational": [
        "তুমি কেমন আছ?",
        "আপনার নাম কী?",
        "আপনি কী করেন?",
        "আমাকে সাহায্য করতে পারেন?",
        "ধন্যবাদ",
    ],
    "english_conversational": [
        "How are you?",
        "What is your name?",
        "What do you do?",
        "Can you help me?",
        "Thank you",
    ],
    "banglish_understanding": [
        "Tumi ki Bangla bujhte paro?",
        "Amake ekta example diye explain koro",
        "Neural network kivabe kaj kore?",
        "Tumi kemon acho?",
        "Dhonnobad",
    ],
    "factual_qa": [
        "What is the capital of Bangladesh?",
        "What is photosynthesis?",
        "What is gravity?",
        "What is a computer?",
        "What is democracy?",
    ],
    "explanation": [
        "Explain how a neural network works.",
        "Explain the water cycle.",
        "Explain photosynthesis.",
        "Explain what gravity is.",
        "Explain democracy.",
    ],
    "arithmetic": [
        "What is 2+2?",
        "What is 10*15?",
        "What is 100/4?",
        "What is 25-10?",
        "What is 7*8?",
    ],
    "reasoning": [
        "If A is before B and B is before C, who is first?",
        "All birds can fly. A penguin is a bird. Can a penguin fly?",
        "Rahim is taller than Karim. Is Rahim the tallest?",
        "What comes first in a sequence?",
        "Is this a contradiction?",
    ],
    "creative_writing": [
        "Write a short story.",
        "Write a poem.",
        "Describe a sunset.",
        "Write about a dream.",
        "Create a fictional character.",
    ],
    "multi_turn_context": [
        "What is the capital of Bangladesh? What is its population?",
        "What is 2+2? What is 3+3?",
        "Who are you? What can you do?",
    ],
    "instruction_following": [
        "Summarize this text in one sentence.",
        "Translate to Bengali.",
        "Write in bullet points.",
        "Be concise.",
        "Give an example.",
    ],
}

def detect_language(text):
    """Detect language of text"""
    try:
        dl = detect_language_v2(text)
        return dl["lang"]
    except:
        return "unknown"

def calculate_relevance(output, category):
    """Heuristic relevance check"""
    if not output or len(output.strip()) < 3:
        return 0.0
    
    output_lower = output.lower()
    
    # Category-specific keyword checks
    if category == "arithmetic":
        has_number = any(c.isdigit() for c in output)
        return 0.8 if has_number else 0.2
    
    if category == "bengali_conversational":
        has_bengali = any('\u0980' <= c <= '\u09FF' for c in output)
        return 0.8 if has_bengali else 0.2
    
    if category == "english_conversational":
        has_english = any('a' <= c <= 'z' or 'A' <= c <= 'Z' for c in output)
        return 0.8 if has_english else 0.2
    
    # Default: check if output is not empty or repetitive
    words = output.split()
    if len(words) < 2:
        return 0.3
    
    unique_ratio = len(set(words)) / len(words)
    return min(unique_ratio, 1.0)

def detect_repetition(output):
    """Detect excessive repetition"""
    words = output.split()
    if len(words) < 4:
        return False
    
    unique_ratio = len(set(words)) / len(words)
    return unique_ratio < 0.3

def detect_gibberish(output):
    """Detect gibberish (unknown tokens, special chars)"""
    if not output or len(output.strip()) < 3:
        return True
    
    # Check for unknown tokens
    if "<unk>" in output or "<0x" in output:
        return True
    
    # Check for excessive special characters
    special_count = sum(1 for c in output if not c.isalnum() and not c.isspace())
    total = len(output)
    if total > 0 and special_count / total > 0.3:
        return True
    
    return False

def benchmark_model(model_id, n_attempts=3):
    """Benchmark a single model"""
    print(f"\n{'='*80}")
    print(f"Benchmarking: {model_id}")
    print(f"{'='*80}")
    
    results = {}
    
    for category, prompts in BENCHMARK_PROMPTS.items():
        category_results = []
        
        for prompt in prompts:
            attempt_results = []
            
            for attempt in range(n_attempts):
                try:
                    t0 = time.time()
                    txt, prov = registry.generate(
                        model_id,
                        prompt,
                        max_new_tokens=64,
                        temperature=0.7,
                        do_sample=True
                    )
                    latency_ms = (time.time() - t0) * 1000
                    
                    # Detect output language
                    output_lang = detect_language(txt)
                    
                    # Calculate metrics
                    relevance = calculate_relevance(txt, category)
                    is_repetitive = detect_repetition(txt)
                    is_gibberish = detect_gibberish(txt)
                    is_empty = not txt or len(txt.strip()) < 3
                    
                    attempt_results.append({
                        "prompt": prompt,
                        "output": txt,
                        "output_lang": output_lang,
                        "latency_ms": latency_ms,
                        "relevance": relevance,
                        "is_repetitive": is_repetitive,
                        "is_gibberish": is_gibberish,
                        "is_empty": is_empty,
                        "model_used": prov.get("model_id"),
                    })
                except Exception as e:
                    attempt_results.append({
                        "prompt": prompt,
                        "error": str(e),
                        "is_empty": True,
                    })
            
            category_results.append({
                "prompt": prompt,
                "attempts": attempt_results,
            })
        
        # Aggregate category metrics
        all_outputs = [a for cr in category_results for a in cr["attempts"] if "error" not in a]
        if all_outputs:
            avg_relevance = sum(a["relevance"] for a in all_outputs) / len(all_outputs)
            empty_rate = sum(1 for a in all_outputs if a["is_empty"]) / len(all_outputs)
            gibberish_rate = sum(1 for a in all_outputs if a["is_gibberish"]) / len(all_outputs)
            repetitive_rate = sum(1 for a in all_outputs if a["is_repetitive"]) / len(all_outputs)
            avg_latency = sum(a["latency_ms"] for a in all_outputs) / len(all_outputs)
        else:
            avg_relevance = 0.0
            empty_rate = 1.0
            gibberish_rate = 0.0
            repetitive_rate = 0.0
            avg_latency = 0.0
        
        results[category] = {
            "results": category_results,
            "avg_relevance": avg_relevance,
            "empty_rate": empty_rate,
            "gibberish_rate": gibberish_rate,
            "repetitive_rate": repetitive_rate,
            "avg_latency_ms": avg_latency,
        }
        
        print(f"{category}: relevance={avg_relevance:.2f}, empty={empty_rate:.2f}, gibberish={gibberish_rate:.2f}")
    
    return results

def main():
    print("=" * 80)
    print("NEXUSAI MODEL EVALUATION BENCHMARK")
    print("=" * 80)
    
    models = ["nexus-core-01", "nexus-core-02", "nexus-core-03", "nexus-core-04", "nexus-medium"]
    
    all_results = {}
    
    for model_id in models:
        try:
            results = benchmark_model(model_id, n_attempts=2)  # 2 attempts for speed
            all_results[model_id] = results
        except Exception as e:
            print(f"Error benchmarking {model_id}: {e}")
            all_results[model_id] = {"error": str(e)}
    
    # Save results
    output_path = os.path.join(os.path.dirname(__file__), "benchmark_results.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    print(f"\nBenchmark results saved to: {output_path}")
    
    # Summary
    print("\n" + "=" * 80)
    print("BENCHMARK SUMMARY")
    print("=" * 80)
    
    for model_id, results in all_results.items():
        if "error" in results:
            print(f"{model_id}: ERROR - {results['error']}")
            continue
        
        # Calculate overall score
        categories = list(results.keys())
        avg_relevance = sum(results[c]["avg_relevance"] for c in categories) / len(categories)
        avg_empty = sum(results[c]["empty_rate"] for c in categories) / len(categories)
        avg_gibberish = sum(results[c]["gibberish_rate"] for c in categories) / len(categories)
        
        print(f"\n{model_id}:")
        print(f"  Avg Relevance: {avg_relevance:.2f}")
        print(f"  Empty Rate: {avg_empty:.2f}")
        print(f"  Gibberish Rate: {avg_gibberish:.2f}")
        print(f"  Status: {'COLLAPSED' if avg_empty > 0.8 or avg_gibberish > 0.5 else 'FUNCTIONAL' if avg_relevance > 0.5 else 'POOR'}")

if __name__ == "__main__":
    main()
