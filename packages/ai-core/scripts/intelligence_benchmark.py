# ============================================================
# NEXUSAI INTELLIGENCE BENCHMARK — LOCAL MODELS
# ============================================================
# Benchmarks Core-01, Core-02, Core-04 on multilingual capabilities

import torch
import sys
import os
from pathlib import Path

AI_CORE = Path("C:/Users/Nusaiba/Desktop/Ai Breand/packages/ai-core")
sys.path.insert(0, str(AI_CORE))
sys.path.insert(0, str(AI_CORE / "models"))

print("="*70)
print("NEXUSAI INTELLIGENCE BENCHMARK")
print("="*70)

# Load registry
ml_service_path = AI_CORE / "ml-service"
sys.path.insert(0, str(ml_service_path))
from model_registry import registry

print("\nAvailable models:")
models = registry.list_models()
for m in models:
    print(f"  {m['name']}: {m['expected_params']:,} params, status={m['status']}")

# Benchmark prompts
BENCHMARK_PROMPTS = {
    "bengali": [
        "বাংলাদেশের রাজধানী কোথায়?",
        "আমি কীভাবে ঢাকায় যাব?",
        "আজকের আবহাওয়া কেমন?",
        "তুমি কী পড়াশোনা কর?",
    ],
    "english": [
        "What is the capital of Bangladesh?",
        "How do I get to Dhaka?",
        "What is the weather today?",
        "What are you studying?",
    ],
    "banglish": [
        "Bangladesher rajdhani kothay?",
        "Ami kivabe Dhakay jabo?",
        "Ajker weather kemon?",
        "Tumi ki porashona koro?",
    ],
    "math": [
        "5 + 3 = ?",
        "12 * 4 = ?",
        "100 / 5 = ?",
        "What is 15% of 200?",
    ],
    "reasoning": [
        "If I have 3 apples and eat 1, how many do I have?",
        "Which is larger: 1000 or 999?",
        "What comes after Tuesday?",
    ],
    "conversation": [
        "Hello, how are you?",
        "Tell me about yourself.",
        "What can you do?",
    ]
}

# Run benchmarks
results = {}

for model_id in ["nexus-core-01", "nexus-core-02", "nexus-core-04"]:
    print(f"\n{'='*70}")
    print(f"Benchmarking: {model_id}")
    print(f"{'='*70}")
    
    try:
        model_results = {}
        
        for category, prompts in BENCHMARK_PROMPTS.items():
            print(f"\n--- {category.upper()} ---")
            category_results = []
            
            for prompt in prompts:
                try:
                    text, prov = registry.generate(model_id, prompt, max_new_tokens=50, temperature=0.8)
                    print(f"Prompt: {prompt}")
                    print(f"Response: {text[:100]}...")
                    print(f"Neural: {prov.get('neural_generation_executed', False)}")
                    category_results.append({
                        'prompt': prompt,
                        'response': text,
                        'neural': prov.get('neural_generation_executed', False)
                    })
                except Exception as e:
                    print(f"ERROR: {e}")
                    category_results.append({
                        'prompt': prompt,
                        'response': f"ERROR: {str(e)}",
                        'neural': False
                    })
            
            model_results[category] = category_results
        
        results[model_id] = model_results
        
    except Exception as e:
        print(f"Model {model_id} failed: {e}")
        results[model_id] = {"error": str(e)}

# Save results
import json
output_path = AI_CORE / "docs" / "architecture" / "audits" / "PHASE2_BENCHMARK_RESULTS.json"
output_path.parent.mkdir(parents=True, exist_ok=True)

with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2)

print(f"\n{'='*70}")
print("BENCHMARK COMPLETE")
print(f"{'='*70}")
print(f"Results saved to: {output_path}")
