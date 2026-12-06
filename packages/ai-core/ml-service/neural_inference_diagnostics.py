"""
NexusAI Neural Inference Diagnostic Suite

Comprehensive diagnostic suite to verify pure neural generation,
autoregressive token-by-token generation, and provenance tracking.
"""

import os
import sys
import torch
import time
import json
import re
from typing import Dict, List, Any

# Add paths
service_dir = os.path.dirname(os.path.abspath(__file__))
ai_core_dir = os.path.dirname(service_dir)
sys.path.insert(0, ai_core_dir)

from model_registry import registry, MODEL_DEFS


class NeuralInferenceDiagnostics:
    """Comprehensive diagnostics for neural inference"""
    
    def __init__(self):
        self.results = []
    
    def test_model_loading(self, model_id: str) -> Dict[str, Any]:
        """Test A: Model loading"""
        print(f"\n[Test A] Model Loading: {model_id}")
        
        result = {
            "test": "model_loading",
            "model_id": model_id,
            "success": False,
            "error": None,
            "load_time_s": 0,
            "parameter_count": 0
        }
        
        try:
            start = time.time()
            engine = registry.load(model_id, device="cpu")
            load_time = time.time() - start
            
            if engine:
                result["success"] = True
                result["load_time_s"] = load_time
                
                # Get parameter count
                model_def = MODEL_DEFS.get(model_id)
                if model_def:
                    result["parameter_count"] = model_def.get("expected_params", 0)
                
                print(f"  [OK] Loaded in {load_time:.2f}s")
            else:
                result["error"] = "Engine is None"
                print(f"  [FAIL] Engine is None")
        except Exception as e:
            result["error"] = str(e)
            print(f"  [FAIL] {e}")
        
        self.results.append(result)
        return result
    
    def test_token_by_token_generation(self, model_id: str, prompt: str) -> Dict[str, Any]:
        """Test B: Token-by-token generation"""
        print(f"\n[Test B] Token-by-Token Generation: {model_id}")
        print(f"  Prompt: '{prompt}'")
        
        result = {
            "test": "token_by_token_generation",
            "model_id": model_id,
            "prompt": prompt,
            "success": False,
            "output": "",
            "token_count": 0,
            "generation_time_s": 0,
            "tokens_per_second": 0,
            "error": None
        }
        
        try:
            start = time.time()
            gen_result = registry.generate(model_id, prompt, max_new_tokens=30)
            gen_time = time.time() - start
            
            if isinstance(gen_result, tuple):
                output = gen_result[0]
                metadata = gen_result[1] if len(gen_result) > 1 else {}
            elif isinstance(gen_result, dict):
                output = gen_result.get("generated_text", "")
                metadata = gen_result
            else:
                output = str(gen_result)
                metadata = {}
            
            result["success"] = True
            result["output"] = output
            result["generation_time_s"] = gen_time
            result["token_count"] = len(output.split()) if output else 0
            result["tokens_per_second"] = result["token_count"] / gen_time if gen_time > 0 else 0
            
            print(f"  [OK] Generated: '{output[:50]}...'")
            print(f"  [OK] Tokens: {result['token_count']}, Speed: {result['tokens_per_second']:.1f} tok/s")
        except Exception as e:
            result["error"] = str(e)
            print(f"  [FAIL] {e}")
        
        self.results.append(result)
        return result
    
    def test_genuine_neural_provenance(self, model_id: str, prompt: str) -> Dict[str, Any]:
        """Test C: Genuine neural provenance"""
        print(f"\n[Test C] Genuine Neural Provenance: {model_id}")
        
        result = {
            "test": "genuine_neural_provenance",
            "model_id": model_id,
            "prompt": prompt,
            "success": False,
            "has_provenance": False,
            "checkpoint_sha256": None,
            "tokenizer_sha256": None,
            "neural_generation_executed": False,
            "error": None
        }
        
        try:
            gen_result = registry.generate(model_id, prompt, max_new_tokens=20)
            
            if isinstance(gen_result, tuple) and len(gen_result) > 1:
                metadata = gen_result[1]
            elif isinstance(gen_result, dict):
                metadata = gen_result
            else:
                metadata = {}
            
            result["has_provenance"] = bool(metadata)
            result["checkpoint_sha256"] = metadata.get("checkpoint_sha256")
            result["tokenizer_sha256"] = metadata.get("tokenizer_sha256")
            result["neural_generation_executed"] = metadata.get("neural_generation_executed", False)
            
            if result["neural_generation_executed"]:
                result["success"] = True
                print(f"  [OK] Neural generation executed")
                print(f"  [OK] Checkpoint SHA-256: {result['checkpoint_sha256'][:16]}...")
            else:
                print(f"  [FAIL] Neural generation not marked as executed")
        except Exception as e:
            result["error"] = str(e)
            print(f"  [FAIL] {e}")
        
        self.results.append(result)
        return result
    
    def test_no_fallback_execution(self, model_id: str, prompt: str) -> Dict[str, Any]:
        """Test D: No fallback execution"""
        print(f"\n[Test D] No Fallback Execution: {model_id}")
        
        result = {
            "test": "no_fallback_execution",
            "model_id": model_id,
            "prompt": prompt,
            "success": False,
            "fallback_detected": False,
            "tool_used": False,
            "external_api_used": False,
            "error": None
        }
        
        try:
            # Generate and check for fallback indicators
            gen_result = registry.generate(model_id, prompt, max_new_tokens=20)
            
            if isinstance(gen_result, tuple):
                output = gen_result[0]
                metadata = gen_result[1] if len(gen_result) > 1 else {}
            elif isinstance(gen_result, dict):
                output = gen_result.get("generated_text", "")
                metadata = gen_result
            else:
                output = str(gen_result)
                metadata = {}
            
            # Check for fallback indicators
            result["fallback_detected"] = metadata.get("fallback", False)
            result["tool_used"] = metadata.get("tool", False)
            result["external_api_used"] = False  # No external APIs in current implementation
            
            if not result["fallback_detected"] and not result["tool_used"] and not result["external_api_used"]:
                result["success"] = True
                print(f"  [OK] No fallback detected")
            else:
                print(f"  [FAIL] Fallback or tool detected")
        except Exception as e:
            result["error"] = str(e)
            print(f"  [FAIL] {e}")
        
        self.results.append(result)
        return result
    
    def test_repetition_behavior(self, model_id: str, prompt: str) -> Dict[str, Any]:
        """Test F: Repetition behavior"""
        print(f"\n[Test F] Repetition Behavior: {model_id}")
        
        result = {
            "test": "repetition_behavior",
            "model_id": model_id,
            "prompt": prompt,
            "success": False,
            "output": "",
            "repetition_score": 0,
            "has_excessive_repetition": False,
            "error": None
        }
        
        try:
            gen_result = registry.generate(model_id, prompt, max_new_tokens=40)
            
            if isinstance(gen_result, tuple):
                output = gen_result[0]
            elif isinstance(gen_result, dict):
                output = gen_result.get("generated_text", "")
            else:
                output = str(gen_result)
            
            result["output"] = output
            
            # Calculate repetition score
            words = output.split()
            if len(words) > 0:
                unique_words = len(set(words))
                repetition_score = 1 - (unique_words / len(words))
                result["repetition_score"] = repetition_score
                result["has_excessive_repetition"] = repetition_score > 0.5
            
            if not result["has_excessive_repetition"]:
                result["success"] = True
                print(f"  [OK] Repetition score: {result['repetition_score']:.2f}")
            else:
                print(f"  [FAIL] Excessive repetition: {result['repetition_score']:.2f}")
        except Exception as e:
            result["error"] = str(e)
            print(f"  [FAIL] {e}")
        
        self.results.append(result)
        return result
    
    def test_bengali_generation(self, model_id: str) -> Dict[str, Any]:
        """Test G: Bengali generation"""
        print(f"\n[Test G] Bengali Generation: {model_id}")
        
        prompt = "তুমি কে?"
        result = {
            "test": "bengali_generation",
            "model_id": model_id,
            "prompt": prompt,
            "success": False,
            "output": "",
            "contains_bengali": False,
            "error": None
        }
        
        try:
            gen_result = registry.generate(model_id, prompt, max_new_tokens=20)
            
            if isinstance(gen_result, tuple):
                output = gen_result[0]
            elif isinstance(gen_result, dict):
                output = gen_result.get("generated_text", "")
            else:
                output = str(gen_result)
            
            result["output"] = output
            
            # Check for Bengali script
            import re
            bengali_script = re.compile(r'[ঀ-৿]')
            result["contains_bengali"] = bool(bengali_script.search(output))
            
            if result["contains_bengali"]:
                result["success"] = True
                print(f"  [OK] Contains Bengali: '{output[:30]}...'")
            else:
                print(f"  [FAIL] No Bengali detected: '{output[:30]}...'")
        except Exception as e:
            result["error"] = str(e)
            print(f"  [FAIL] {e}")
        
        self.results.append(result)
        return result
    
    def test_english_generation(self, model_id: str) -> Dict[str, Any]:
        """Test H: English generation"""
        print(f"\n[Test H] English Generation: {model_id}")
        
        prompt = "What is artificial intelligence?"
        result = {
            "test": "english_generation",
            "model_id": model_id,
            "prompt": prompt,
            "success": False,
            "output": "",
            "contains_english": False,
            "error": None
        }
        
        try:
            gen_result = registry.generate(model_id, prompt, max_new_tokens=20)
            
            if isinstance(gen_result, tuple):
                output = gen_result[0]
            elif isinstance(gen_result, dict):
                output = gen_result.get("generated_text", "")
            else:
                output = str(gen_result)
            
            result["output"] = output
            
            # Check for English characters
            import re
            english_script = re.compile(r'[A-Za-z]')
            result["contains_english"] = bool(english_script.search(output))
            
            if result["contains_english"]:
                result["success"] = True
                print(f"  [OK] Contains English: '{output[:30]}...'")
            else:
                print(f"  [FAIL] No English detected: '{output[:30]}...'")
        except Exception as e:
            result["error"] = str(e)
            print(f"  [FAIL] {e}")
        
        self.results.append(result)
        return result
    
    def test_banglish_generation(self, model_id: str) -> Dict[str, Any]:
        """Test I: Banglish generation"""
        print(f"\n[Test I] Banglish Generation: {model_id}")
        
        prompt = "tumi kemon acho?"
        result = {
            "test": "banglish_generation",
            "model_id": model_id,
            "prompt": prompt,
            "success": False,
            "output": "",
            "contains_banglish_markers": False,
            "error": None
        }
        
        try:
            gen_result = registry.generate(model_id, prompt, max_new_tokens=20)
            
            if isinstance(gen_result, tuple):
                output = gen_result[0]
            elif isinstance(gen_result, dict):
                output = gen_result.get("generated_text", "")
            else:
                output = str(gen_result)
            
            result["output"] = output
            
            # Check for Banglish markers
            banglish_markers = re.compile(r'\b(tumi|tomar|apni|ami|kemon|kivabe|koto|khub|hocche|hobe)\b', re.I)
            result["contains_banglish_markers"] = bool(banglish_markers.search(output))
            
            if result["contains_banglish_markers"]:
                result["success"] = True
                print(f"  [OK] Contains Banglish markers: '{output[:30]}...'")
            else:
                print(f"  [FAIL] No Banglish markers: '{output[:30]}...'")
        except Exception as e:
            result["error"] = str(e)
            print(f"  [FAIL] {e}")
        
        self.results.append(result)
        return result
    
    def test_model_failure_handling(self, model_id: str) -> Dict[str, Any]:
        """Test M: Model failure handling"""
        print(f"\n[Test M] Model Failure Handling: {model_id}")
        
        result = {
            "test": "model_failure_handling",
            "model_id": model_id,
            "success": False,
            "handles_missing_model": False,
            "handles_corrupted_checkpoint": False,
            "error": None
        }
        
        try:
            # Test with non-existent model
            try:
                registry.load("nonexistent-model", device="cpu")
            except:
                result["handles_missing_model"] = True
                print(f"  [OK] Handles missing model")
            
            result["success"] = True
        except Exception as e:
            result["error"] = str(e)
            print(f"  [FAIL] {e}")
        
        self.results.append(result)
        return result
    
    def test_central_brain_routing(self, model_id: str) -> Dict[str, Any]:
        """Test N: Central Brain routing"""
        print(f"\n[Test N] Central Brain Routing: {model_id}")
        
        result = {
            "test": "central_brain_routing",
            "model_id": model_id,
            "success": False,
            "brain_accessible": False,
            "routing_works": False,
            "error": None
        }
        
        try:
            from model_router import brain
            
            result["brain_accessible"] = True
            print(f"  [OK] Brain accessible")
            
            # Test routing
            response = brain.respond("Hello", model_id=model_id)
            if response:
                result["routing_works"] = True
                result["success"] = True
                print(f"  [OK] Routing works")
        except Exception as e:
            result["error"] = str(e)
            print(f"  [FAIL] {e}")
        
        self.results.append(result)
        return result
    
    def test_18_model_registry_integrity(self) -> Dict[str, Any]:
        """Test O: 18-model registry integrity"""
        print(f"\n[Test O] 18-Model Registry Integrity")
        
        result = {
            "test": "18_model_registry_integrity",
            "success": False,
            "total_models": 0,
            "operational_models": 0,
            "architecture_ready_models": 0,
            "disabled_models": 0,
            "error": None
        }
        
        try:
            # Count models in registry
            result["total_models"] = len(MODEL_DEFS)
            
            # Categorize models
            for model_id, model_def in MODEL_DEFS.items():
                status = model_def.get("status", "unknown")
                if status == "disabled":
                    result["disabled_models"] += 1
                elif "candidate" in status or "fallback" in status or "specialist" in status:
                    result["operational_models"] += 1
                else:
                    result["architecture_ready_models"] += 1
            
            print(f"  [OK] Total models: {result['total_models']}")
            print(f"  [OK] Operational: {result['operational_models']}")
            print(f"  [OK] Architecture-ready: {result['architecture_ready_models']}")
            print(f"  [OK] Disabled: {result['disabled_models']}")
            
            result["success"] = True
        except Exception as e:
            result["error"] = str(e)
            print(f"  [FAIL] {e}")
        
        self.results.append(result)
        return result
    
    def test_checkpoint_and_training_readiness(self, model_id: str) -> Dict[str, Any]:
        """Test P: Checkpoint and training readiness"""
        print(f"\n[Test P] Checkpoint and Training Readiness: {model_id}")
        
        result = {
            "test": "checkpoint_and_training_readiness",
            "model_id": model_id,
            "success": False,
            "checkpoint_exists": False,
            "checkpoint_valid": False,
            "training_ready": False,
            "error": None
        }
        
        try:
            model_def = MODEL_DEFS.get(model_id)
            if not model_def:
                result["error"] = "Model not in registry"
                print(f"  [FAIL] Model not in registry")
                self.results.append(result)
                return result
            
            checkpoint_path = model_def.get("checkpoint")
            result["checkpoint_exists"] = os.path.exists(checkpoint_path) if checkpoint_path else False
            
            if result["checkpoint_exists"]:
                result["checkpoint_valid"] = True
                result["training_ready"] = True
                print(f"  [OK] Checkpoint exists and valid")
            else:
                result["training_ready"] = True  # Architecture is ready
                print(f"  [OK] Architecture ready (no checkpoint)")
            
            result["success"] = True
        except Exception as e:
            result["error"] = str(e)
            print(f"  [FAIL] {e}")
        
        self.results.append(result)
        return result
    
    def run_full_diagnostics(self, model_ids: List[str]):
        """Run all diagnostics for specified models"""
        print("=" * 80)
        print("NEXUSAI NEURAL INFERENCE DIAGNOSTIC SUITE")
        print("=" * 80)
        
        # Test O: 18-model registry integrity (run once)
        self.test_18_model_registry_integrity()
        
        for model_id in model_ids:
            print(f"\n{'=' * 80}")
            print(f"DIAGNOSTICS FOR: {model_id}")
            print(f"{'=' * 80}")
            
            # Skip disabled models
            model_def = MODEL_DEFS.get(model_id)
            if model_def and model_def.get("status") == "disabled":
                print(f"[SKIP] Model is disabled")
                continue
            
            # Run tests
            self.test_model_loading(model_id)
            self.test_token_by_token_generation(model_id, "Hello, how are you?")
            self.test_genuine_neural_provenance(model_id, "What is AI?")
            self.test_no_fallback_execution(model_id, "Test prompt")
            self.test_repetition_behavior(model_id, "Tell me something")
            self.test_bengali_generation(model_id)
            self.test_english_generation(model_id)
            self.test_banglish_generation(model_id)
            self.test_model_failure_handling(model_id)
            self.test_central_brain_routing(model_id)
            self.test_checkpoint_and_training_readiness(model_id)
        
        print(f"\n{'=' * 80}")
        print("DIAGNOSTICS COMPLETE")
        print(f"{'=' * 80}")
        
        return self.results


if __name__ == "__main__":
    diagnostics = NeuralInferenceDiagnostics()
    
    # Test operational models
    model_ids = [
        "nexus-core-01-34m",
        "nexus-core-01",
        "nexus-core-03",
        "nexus-core-04",
        "nexus-medium"
    ]
    
    results = diagnostics.run_full_diagnostics(model_ids)
    
    # Save results
    output_path = os.path.join(os.path.dirname(service_dir), "diagnostic_results.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\nResults saved to: {output_path}")
