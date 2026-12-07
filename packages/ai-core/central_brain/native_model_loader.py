"""
NexusAI Native Model Loader
Load and execute native NexusAI models

Creator: Hasibul Only
"""
import os
import sys
import torch

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ML_SERVICE = os.path.join(AI_CORE, "ml-service")
CORE01 = os.path.join(AI_CORE, "core01")
MODELS = os.path.join(AI_CORE, "models")

for p in [AI_CORE, ML_SERVICE, CORE01, MODELS]:
    if p not in sys.path:
        sys.path.insert(0, p)

class NativeModelLoader:
    """Load and execute native NexusAI models"""
    
    def __init__(self):
        self.models = {}
        self.engines = {}
        
    def load_model(self, model_id: str, device: str = "cpu"):
        """Load a native model by ID using actual Core-01 inference engine"""
        try:
            from model_registry import ModelRegistry
            registry = ModelRegistry()
            model_def = registry.get(model_id)
            
            if not model_def:
                return False
            
            checkpoint_path = model_def.get("checkpoint")
            if not checkpoint_path or not os.path.exists(checkpoint_path):
                print(f"[NativeModelLoader] Checkpoint not found: {checkpoint_path}")
                return False
            
            # For Core-01 models, use the actual inference engine
            if model_def.get("loader") == "core01":
                try:
                    from nexusai_core_01.config.model_config import NexusAICore01Config
                    from core01.inference import create_inference_engine
                    
                    # Create config from model definition
                    config_dict = model_def.get("config", {})
                    config = NexusAICore01Config(
                        d_model=config_dict.get("d_model", 256),
                        n_layers=config_dict.get("n_layers", 6),
                        n_heads=config_dict.get("n_heads", 8),
                        d_ff=config_dict.get("d_ff", 1024),
                        max_len=config_dict.get("max_len", 512),
                        vocab_size=config_dict.get("vocab_size", 8000)
                    )
                    
                    # Create inference engine with checkpoint
                    engine = create_inference_engine(config, checkpoint_path, device=device)
                    
                    self.engines[model_id] = {
                        "engine": engine,
                        "name": model_def.get("name"),
                        "checkpoint": checkpoint_path,
                        "status": "loaded",
                        "provenance": "NATIVE_NEURAL",
                        "device": device
                    }
                    
                    print(f"[NativeModelLoader] Successfully loaded {model_def.get('name')} on {device}")
                    return True
                    
                except Exception as e:
                    print(f"[NativeModelLoader] Core-01 loading failed: {e}")
                    return False
            
            # SFT cores load through the shared ML registry so C7 uses the
            # same weights and chat serialization as the live ML service.
            if model_def.get("loader") in ("nexus_sft", "medium"):
                try:
                    from model_registry import registry

                    class _RegistryGenerator:
                        def __init__(self, model_id):
                            self.model_id = model_id

                        def generate(self, prompt, max_new_tokens=64, **kw):
                            txt, prov = registry.generate(
                                self.model_id, prompt, max_new_tokens=max_new_tokens
                            )
                            return {"generated_text": txt, "provenance": prov}

                    self.engines[model_id] = {
                        "engine": _RegistryGenerator(model_id),
                        "name": model_def.get("name"),
                        "checkpoint": checkpoint_path,
                        "status": "loaded",
                        "provenance": "NATIVE_NEURAL",
                        "device": device,
                    }
                    print(f"[NativeModelLoader] Loaded {model_id} via ML registry")
                    return True
                except Exception as e:
                    print(f"[NativeModelLoader] Registry loading failed for {model_id}: {e}")
                    return False

            # For other model types, would need their respective loaders
            print(f"[NativeModelLoader] Model loader '{model_def.get('loader')}' not yet implemented")
            return False            
        except Exception as e:
            print(f"[NativeModelLoader] Error loading model {model_id}: {e}")
            return False
    
    def execute_inference(self, model_id: str, input_text: str, max_new_tokens: int = 64):
        """Execute native inference using loaded engine"""
        if model_id not in self.engines:
            if not self.load_model(model_id):
                return {
                    "error": f"Model {model_id} not available",
                    "provenance": "FAILED",
                    "status": "model_not_loaded"
                }

        engine_info = self.engines[model_id]
        engine = engine_info["engine"]

        try:
            print(f"[NativeModelLoader] Generating with input: '{input_text[:50]}...' max_tokens={max_new_tokens}")
            result = engine.generate(
                prompt=input_text,
                max_new_tokens=max_new_tokens,
                temperature=0.7,
                do_sample=True
            )

            if result.get("warning"):
                print(f"[NativeModelLoader] Generation warning: {result.get('warning')}")
                return {
                    "output": "",
                    "warning": result.get("warning"),
                    "message": result.get("message"),
                    "model_id": model_id,
                    "provenance": "FAILED",
                    "status": result.get("warning")
                }

            generated_text = result.get("generated_text", "")
            print(f"[NativeModelLoader] Generated text length: {len(generated_text)} chars")
            if generated_text:
                print(f"[NativeModelLoader] Generated: '{generated_text[:100]}...'")
            else:
                print(f"[NativeModelLoader] EMPTY_GENERATION - no text generated")

            return {
                "output": generated_text,
                "model_id": model_id,
                "model_name": engine_info["name"],
                "provenance": "NATIVE_NEURAL",
                "status": "success" if generated_text else "EMPTY_GENERATION",
                "device": engine_info["device"]
            }

        except Exception as e:
            print(f"[NativeModelLoader] Inference error: {e}")
            return {
                "error": str(e),
                "model_id": model_id,
                "provenance": "FAILED",
                "status": "inference_error"
            }
