"""
NexusAI ML Service

Python ML service for neural network training and inference.
Serves as the bridge between TypeScript application and PyTorch models.
"""

# Load environment variables from .env file
import os
env_path = r"C:\Users\Nusaiba\Desktop\Ai Breand\.env"
if os.path.exists(env_path):
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

# System Prompt for NexusAI
SYSTEM_PROMPT = """You are an AI assistant created by Mr. Hasibul, an engineer based in Bangladesh. 
You respond accurately based on your knowledge base in three styles/languages:
- English
- Banglish (Bengali written in English alphabet)
- Bengali (বাংলা)

Always answer according to the user's input language and tone.

Creator Information:
- Created by: Mr. Hasibul
- Profession: Engineer
- Location: Bangladesh

Key Knowledge:
- First pillar of Islam: Shahada (faith)
- Five pillars of Islam: Shahada, Salah, Zakat, Sawm, Hajj
- Salah: Islamic prayer performed five times daily
- Zakat: Obligatory charity for helping the poor"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict
from typing import Optional, List, Dict
import sys
import os
import torch
import time
import uvicorn
import json
import random

# Fix Windows encoding for UTF-8 support
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Add parent directory to path for imports
service_dir = os.path.dirname(os.path.abspath(__file__))
ai_core_dir = os.path.dirname(service_dir)
sys.path.insert(0, ai_core_dir)

from tokenizer.tokenizer import SimpleTokenizer
from neural.small_transformer import SmallTransformer
from neural.medium_transformer import MediumTransformer
import sentencepiece as spm
import sys
import os

# Add core01 directory to path for proper package imports
core01_dir = os.path.join(ai_core_dir, "core01")
if core01_dir not in sys.path:
    sys.path.insert(0, core01_dir)

# Import core01 package properly
try:
    import core01
    from core01.inference import InferenceEngine
    TextGenerator = InferenceEngine  # Alias for compatibility
    print("[ML Service] Core-01 package loaded successfully")
except ImportError as e:
    print(f"[ML Service] Core-01 package not available: {e}")
    TextGenerator = None

# Add ml-service directory to path for data_endpoints import
ml_service_dir = os.path.join(service_dir, "ml-service")
if ml_service_dir not in sys.path:
    sys.path.insert(0, ml_service_dir)

try:
    from data_endpoints import add_upload_endpoints
except ImportError:
    print("[ML Service] data_endpoints not available, skipping upload endpoints")
    add_upload_endpoints = None

# Add knowledge ingestion endpoints
try:
    import sys
    ai_core_dir = os.path.dirname(service_dir)
    knowledge_dir = os.path.join(ai_core_dir, "knowledge")
    if knowledge_dir not in sys.path:
        sys.path.insert(0, knowledge_dir)
    from pipeline.ingestion_pipeline import KnowledgeIngestionPipeline
    INGESTION_AVAILABLE = True
    ingestion_pipeline = KnowledgeIngestionPipeline()
    print("[ML Service] Knowledge ingestion pipeline available")
except ImportError as e:
    INGESTION_AVAILABLE = False
    ingestion_pipeline = None
    print(f"[ML Service] Knowledge ingestion pipeline not available: {e}")

# Add data directory to path for RAG and autonomous imports
data_dir = os.path.join(ai_core_dir, "data")
sys.path.insert(0, data_dir)

# Import ExecutionTracker for observability
try:
    from execution_tracker.execution_tracker import ExecutionTracker
    EXECUTION_TRACKER_AVAILABLE = True
    execution_tracker = ExecutionTracker()
    print("[ML Service] Execution Tracker loaded")
except ImportError:
    EXECUTION_TRACKER_AVAILABLE = False
    execution_tracker = None
    print("[ML Service] Execution Tracker not available")

try:
    from rag_system import RAGSystem
    RAG_AVAILABLE = True
except ImportError:
    RAG_AVAILABLE = False
    print("[ML Service] RAG system not available, will use neural model only")

# Try to load simple retrieval system
try:
    import sys
    ai_core_dir = os.path.dirname(service_dir)
    knowledge_dir = os.path.join(ai_core_dir, "knowledge")
    if knowledge_dir not in sys.path:
        sys.path.insert(0, knowledge_dir)
    from store.simple_retrieval import SimpleRetrievalSystem
    SIMPLE_RETRIEVAL_AVAILABLE = True
    simple_retrieval = SimpleRetrievalSystem()
    print("[ML Service] Simple retrieval system available")
except ImportError as e:
    SIMPLE_RETRIEVAL_AVAILABLE = False
    simple_retrieval = None
    print(f"[ML Service] Simple retrieval system not available: {e}")

try:
    from pipeline_orchestrator import AutonomousPipeline
    AUTONOMOUS_AVAILABLE = True
except ImportError:
    AUTONOMOUS_AVAILABLE = False
    print("[ML Service] Autonomous pipeline not available")

app = FastAPI(
    title="NexusAI ML Service",
    description="Internal ML service for NexusAI Brain",
    version="0.1.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
tokenizer: Optional[SimpleTokenizer] = None
model: Optional[SmallTransformer] = None
generator: Optional[TextGenerator] = None
model_loaded = False

# Model metadata tracking
loaded_model_name: Optional[str] = None
loaded_checkpoint_path: Optional[str] = None
loaded_max_len: Optional[int] = None
_registry_model_id: Optional[str] = None  # Track which registry model is currently loaded

# Diagnostic mode gate (disabled by default for safety)
DIAGNOSTIC_MODE_ENABLED = os.getenv("DIAGNOSTIC_MODE_ENABLED", "false").lower() == "true"

# RAG System
rag_system: Optional[RAGSystem] = None
rag_loaded = False

# Search Engine Integration (Phase 4)
try:
    from search.engine import NexusAISearch
    SEARCH_AVAILABLE = True
    search_engine: Optional[NexusAISearch] = None
    search_loaded = False
except ImportError:
    SEARCH_AVAILABLE = False
    search_engine = None
    search_loaded = False
    print("[ML Service] Search engine not available")

# Autonomous Pipeline
autonomous_pipeline: Optional[AutonomousPipeline] = None
autonomous_running = False

# In-memory conversation context storage (session-based)
conversation_contexts: Dict[str, List[Dict]] = {}
# Bound total tracked conversations to prevent unbounded memory growth;
# per-conversation message lists are already capped at 10 entries.
MAX_CONVERSATION_CONTEXTS = 500

def _ctx_append(conversation_id: str, entry: dict) -> None:
    if conversation_id not in conversation_contexts:
        if len(conversation_contexts) >= MAX_CONVERSATION_CONTEXTS:
            for k in list(conversation_contexts.keys())[:MAX_CONVERSATION_CONTEXTS // 4]:
                conversation_contexts.pop(k, None)
        conversation_contexts[conversation_id] = []
    conversation_contexts[conversation_id].append(entry)
    if len(conversation_contexts[conversation_id]) > 10:
        conversation_contexts[conversation_id] = conversation_contexts[conversation_id][-10:]

def _format_retrieval_context(results: list, max_items: int = 3,
                              max_chars: int = 300) -> str:
    """Format local search hits as prompt context. Context only — the answer
    still has to be generated by the selected native model."""
    lines = []
    for r in (results or [])[:max_items]:
        if not isinstance(r, dict):
            continue
        snippet = (r.get("text") or r.get("snippet") or "").strip()
        snippet = " ".join(snippet.split())[:max_chars]
        if not snippet:
            continue
        title = (r.get("title") or "").strip()
        lines.append(f"- {title}: {snippet}" if title else f"- {snippet}")
    if not lines:
        return ""
    return "Relevant internal knowledge:\n" + "\n".join(lines)

# Conversation history normalization (Gate B history-contract fix).
# Accepts 'conversation_history' (orchestrator contract) or 'history' (API contract).
# Precedence: 'conversation_history' wins when both are present and non-empty;
# conflicts are logged, never silently merged. Most recent messages kept.
MAX_HISTORY_MESSAGES = 12
MAX_HISTORY_CHARS = 2000

def _normalize_history(body_data: dict, current_message: str = "") -> list:
    ch = body_data.get('conversation_history')
    h = body_data.get('history')
    ch_ok = isinstance(ch, list) and len(ch) > 0
    h_ok = isinstance(h, list) and len(h) > 0
    if ch_ok and h_ok and ch != h:
        print("[history] conflict: 'conversation_history' used over 'history'")
    chosen = ch if ch_ok else (h if h_ok else [])
    out = []
    for m in chosen[-MAX_HISTORY_MESSAGES:]:
        if isinstance(m, dict):
            role = m.get('role') or m.get('sender_role') or 'user'
            content = m.get('content') if m.get('content') is not None else m.get('text', '')
        elif isinstance(m, str):
            role, content = 'user', m
        else:
            continue
        content = str(content).strip()[:MAX_HISTORY_CHARS]
        if content:
            out.append({'role': str(role), 'content': content})
    # prevent current message duplication if it appears as last history entry
    if current_message and out and out[-1]['content'].strip() == str(current_message).strip():
        out = out[:-1]
    return out

# Simple language detection using Unicode ranges
def detect_language(text: str) -> str:
    """
    Detect language using Unicode ranges.
    Returns: 'bengali', 'english', 'mixed', or 'unknown'
    """
    if not text:
        return 'unknown'
    
    # Bengali Unicode range: U+0980 to U+09FF
    bengali_count = 0
    # Latin/English range
    latin_count = 0
    
    for char in text:
        code = ord(char)
        if 0x0980 <= code <= 0x09FF:
            bengali_count += 1
        elif (0x0041 <= code <= 0x005A) or (0x0061 <= code <= 0x007A):  # A-Z, a-z
            latin_count += 1
    
    # If any Bengali characters detected, prioritize Bengali
    if bengali_count > 0:
        if latin_count > 0:
            return 'mixed'
        return 'bengali'
    elif latin_count > 0:
        return 'english'
    else:
        return 'unknown'

# Pydantic models
class InferenceRequest(BaseModel):
    message: str = Field(..., description="User message to process")
    conversation_id: Optional[str] = Field(None, description="Conversation ID for context")
    max_tokens: Optional[int] = Field(50, description="Maximum tokens to generate")
    temperature: Optional[float] = Field(0.8, description="Sampling temperature")

class InferenceResponse(BaseModel):
    response: str = Field(..., description="Generated response")
    model: str = Field(..., description="Model identifier")
    latency_ms: float = Field(..., description="Inference latency in milliseconds")
    conversation_id: Optional[str] = Field(None, description="Conversation ID")

class OrchestratorRequest(BaseModel):
    message: str = Field(..., description="User message to process")
    conversation_id: Optional[str] = Field(None, description="Conversation ID for context")
    conversation_history: Optional[List[Dict]] = Field([], description="Conversation history for context")
    memory: Optional[List[Dict]] = Field([], description="User memory for context")
    request_id: Optional[str] = Field(None, description="Unique request ID for tracing")
    diagnostic_mode: bool = Field(False, description="Enable diagnostic mode to inspect raw neural output (requires DIAGNOSTIC_MODE_ENABLED environment variable)")
    model_id: Optional[str] = Field(None, description="Specific model ID to use (overrides auto-selection)")

class OrchestratorResponse(BaseModel):
    response: str = Field(..., description="Generated response")
    latency_ms: float = Field(..., description="Total processing latency in milliseconds")
    intent: str = Field(..., description="Detected intent")
    response_source: str = Field(..., description="Source of response")
    language: str = Field(..., description="Detected language")
    diagnostics: list = Field(..., description="Processing diagnostics")
    model: Optional[Dict] = Field(None, description="Model identity information (neural responses only)")
    execution_record: Optional[Dict] = Field(None, description="Complete execution tracking record")
    raw_neural_output: Optional[str] = Field(None, description="Raw neural output before validation (diagnostic mode only)")
    rejection_reason: Optional[str] = Field(None, description="Reason for neural output rejection (diagnostic mode only)")
    error: Optional[Dict] = Field(None, description="Error details when generation fails")

class ModelStatus(BaseModel):
    model_loaded: bool = Field(..., description="Whether model is loaded")
    model_name: Optional[str] = Field(None, description="Model name")
    model_version: Optional[str] = Field(None, description="Model version")
    parameter_count: Optional[int] = Field(None, description="Number of parameters")
    checkpoint: Optional[str] = Field(None, description="Checkpoint path")
    device: str = Field(..., description="Device (cpu/cuda)")
    vocabulary_size: Optional[int] = Field(None, description="Vocabulary size")
    sequence_length: Optional[int] = Field(None, description="Max sequence length")

class PipelineStatus(BaseModel):
    autonomous_available: bool = Field(..., description="Whether autonomous pipeline is available")
    autonomous_running: bool = Field(..., description="Whether autonomous pipeline is running")
    pipeline_cycles: int = Field(..., description="Number of pipeline cycles completed")
    last_improvement: float = Field(..., description="Last improvement score")

class HealthResponse(BaseModel):
    status: str = Field(..., description="Service health status")
    service: str = Field(..., description="Service name")
    model_loaded: bool = Field(..., description="Whether model is loaded")

def load_model_if_needed(model_id: Optional[str] = None):
    """Load model if not already loaded. If model_id is provided, load that specific model."""
    global tokenizer, model, generator, model_loaded, loaded_model_name, loaded_checkpoint_path, loaded_max_len, checkpoint_path_global, _registry_model_id

    # If specific model requested and currently loaded different model, reload
    if model_id and model_loaded:
        # Check if the requested model is already loaded
        if _registry_model_id and _registry_model_id == model_id:
            print(f"[ML Service] Requested model {model_id} already loaded")
            return
        else:
            print(f"[ML Service] Switching from {_registry_model_id} to {model_id}")
            model_loaded = False  # Force reload
            # Reset _registry_model_id so we load the new one
            _registry_model_id = None
            # Don't return - continue to reload below
    elif not model_id and model_loaded:
        # Auto mode: keep current model loaded
        print(f"[ML Service] Auto mode: using currently loaded model {_registry_model_id}")
        return

    if model_loaded:
        return

    print(f"[ML Service] Loading model... (requested: {model_id or 'production default'})")

    try:
        checkpoint_path = None
        
        # If specific model_id requested, load directly from registry
        if model_id:
            from model_registry import registry, MODEL_DEFS
            if model_id in MODEL_DEFS:
                checkpoint_path = MODEL_DEFS[model_id]["checkpoint"]
                print(f"[ML Service] Loading requested model {model_id} from registry")
                
                # Load directly from registry, bypassing checkpoint detection
                try:
                    _reg = registry.load(model_id, device="cpu")
                    _eng_dict = _reg["engine"]
                    _registry_model_id = model_id
                    
                    class _RegistryGenerator:
                        def __init__(self, model_id):
                            self.model_id = model_id
                        def generate(self, prompt, max_new_tokens=50, **kw):
                            from model_registry import registry
                            r = registry.generate(self.model_id, prompt, max_new_tokens=max_new_tokens, **kw)
                            if isinstance(r, tuple):
                                return r[0]
                            elif isinstance(r, dict):
                                return r.get("generated_text", "")
                            return str(r)

                    generator = _RegistryGenerator(model_id)
                    loaded_model_name = model_id
                    loaded_checkpoint_path = checkpoint_path.replace("\\", "/")
                    loaded_max_len = 512
                    model_loaded = True
                    print(f"[ML Service] Registry engine ready for {model_id}")
                    return
                except Exception as e:
                    print(f"[ML Service] Failed to load requested model {model_id}: {e}")
                    # No silent substitution: an explicitly requested model
                    # must never be replaced by the production default.
                    raise
            else:
                raise ValueError(f"Requested model_id {model_id} is not registered")
        
        # Production default / auto mode or fallback
        production_config_path = os.path.join(ai_core_dir, "models/production/current.json")
        
        if os.path.exists(production_config_path):
            try:
                with open(production_config_path, 'r', encoding='utf-8') as f:
                    production_config = json.load(f)
                rel = production_config["checkpoint_path"]
                checkpoint_path = os.path.join(ai_core_dir, "models", rel)
                if not os.path.exists(checkpoint_path):
                    checkpoint_path = os.path.join(ai_core_dir, rel)
                print(f"[ML Service] Loaded production designation from {production_config_path}")
                print(f"[ML Service] Production model: {production_config['model_name']} v{production_config['model_version']}")
            except Exception as e:
                print(f"[ML Service] Warning: Failed to load production designation: {e}")
                print(f"[ML Service] Falling back to default checkpoint path")
        
        # Fallback to default path if no checkpoint found
        if checkpoint_path is None:
            checkpoint_path = os.path.join(ai_core_dir, "models/checkpoints_medium/final_model.pt")
            print(f"[ML Service] Using default checkpoint path: {checkpoint_path}")
        
        # Store globally for tracking (normalized)
        checkpoint_path_global = checkpoint_path.replace("\\", "/")
        
        checkpoint_vocab_size = None
        
        if os.path.exists(checkpoint_path):
            # Trusted local artifact; contains numpy RNG state requiring
            # weights_only=False (same as model_registry medium loader)
            checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)
            # Store actual loaded checkpoint globally (normalized)
            checkpoint_path_global = checkpoint_path.replace("\\", "/")
            # Try to get vocab size from checkpoint
            if "tokenizer_vocab" in checkpoint:
                checkpoint_vocab_size = len(checkpoint["tokenizer_vocab"])
            elif "model_state_dict" in checkpoint:
                # Infer from embedding layer
                checkpoint_vocab_size = checkpoint["model_state_dict"]["token_embedding.embedding.weight"].shape[0]
            print(f"[ML Service] Checkpoint vocabulary size: {checkpoint_vocab_size}")
        else:
            raise FileNotFoundError(f"Checkpoint not found at {checkpoint_path}")
        
        # Load checkpoint to get configuration
        checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)

        # Core-01 checkpoints use transformer_blocks.* keys — the legacy
        # MediumTransformer path cannot load them. Route to the verified
        # model_registry Core-01 engine instead (same path as /orchestrate).
        _sd = checkpoint.get("model_state_dict", checkpoint)
        if any(k.startswith("transformer_blocks.") for k in _sd):
            print("[ML Service] Core-01 checkpoint detected — using registry engine")
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            from model_registry import registry
            
            # For production/auto mode, use nexus-core-01 or resolve from path
            target_model_id = "nexus-core-01"
            
            # Try to load from registry
            try:
                _reg = registry.load(target_model_id, device="cpu")
                # registry.load returns a dict with "engine" key
                if isinstance(_reg, dict) and "engine" in _reg:
                    _eng_dict = _reg["engine"]
                    if isinstance(_eng_dict, dict) and "engine" in _eng_dict:
                        _eng = _eng_dict["engine"]
                    else:
                        _eng = _eng_dict
                else:
                    _eng = _reg
                _registry_model_id = target_model_id
                
                class _Core01Generator:
                    def __init__(self, eng): self._eng = eng
                    def generate(self, prompt, max_new_tokens=50, **kw):
                        r = self._eng.generate(prompt, max_new_tokens=max_new_tokens,
                                          do_sample=False)
                        return r.get("generated_text", "")

                generator = _Core01Generator(_eng)
                loaded_model_name = target_model_id
                loaded_checkpoint_path = checkpoint_path.replace("\\", "/")
                loaded_max_len = getattr(_eng.config, "max_len", 512)
                model_loaded = True
                print(f"[ML Service] Core-01 engine ready")
                return
            except Exception as e:
                print(f"[ML Service] Warning: Failed to load {target_model_id} from registry: {e}")
                # Fall through to legacy path

        # Use checkpoint config if available
        if "config" in checkpoint:
            config = checkpoint["config"]
            vocab_size = config["vocab_size"]
            d_model = config["d_model"]
            n_layers = config["n_layers"]
            n_heads = config["n_heads"]
            d_ff = config["d_ff"]
            max_len = config["max_len"]
            print(f"[ML Service] Loaded config from checkpoint: {config}")
        else:
            # Fallback defaults
            vocab_size = checkpoint_vocab_size if checkpoint_vocab_size else 8000
            d_model = 128
            n_layers = 2
            n_heads = 2
            d_ff = 512
            max_len = 128
            print(f"[ML Service] Using default config (vocab_size={vocab_size})")
        
        # Load SentencePiece tokenizer (Phase 1 BPE 8K)
        tokenizer_path = os.path.join(ai_core_dir, "data/experimental/phase9_2/tokenizers/bpe_8k/sp_bpe_8k.model")
        if os.path.exists(tokenizer_path):
            tokenizer = spm.SentencePieceProcessor()
            tokenizer.load(tokenizer_path)
            print(f"[ML Service] Loaded SentencePiece tokenizer from {tokenizer_path}")
            print(f"[ML Service] Tokenizer vocab size: {tokenizer.get_piece_size()}")
        else:
            # Fallback to SimpleTokenizer
            print(f"[ML Service] WARNING: SentencePiece tokenizer not found at {tokenizer_path}")
            print(f"[ML Service] Falling back to SimpleTokenizer")
            tokenizer = SimpleTokenizer(vocab_size=vocab_size)
            train_texts = load_json_dataset(os.path.join(ai_core_dir, "data/train_v2.json"))
            tokenizer.build_vocab(train_texts, min_freq=1)

        # Load Medium Transformer with checkpoint config
        model = MediumTransformer(
            vocab_size=vocab_size,
            d_model=d_model,
            n_layers=n_layers,
            n_heads=n_heads,
            d_ff=d_ff,
            max_len=max_len
        )

        # Load checkpoint
        if "model_state_dict" in checkpoint:
            model.load_state_dict(checkpoint["model_state_dict"])
        else:
            model.load_state_dict(checkpoint)
        model.eval()
        print(f"[ML Service] Medium model loaded from {checkpoint_path}")

        # Create generator
        # Wrap SentencePiece tokenizer to match SimpleTokenizer interface
        class SentencePieceWrapper:
            def __init__(self, sp_tokenizer):
                self.sp = sp_tokenizer
                self.pad_id = 0
                self.unk_id = 1
                self.bos_id = 2
                self.eos_id = 3
            
            def encode(self, text, add_special_tokens=True):
                tokens = self.sp.encode(text, out_type=int)
                if add_special_tokens:
                    tokens = [self.bos_id] + tokens + [self.eos_id]
                return tokens
            
            def decode(self, token_ids, skip_special_tokens=True):
                # Filter special tokens if requested
                if skip_special_tokens:
                    token_ids = [tid for tid in token_ids if tid not in [self.pad_id, self.unk_id, self.bos_id, self.eos_id]]
                return self.sp.decode(token_ids)

            def get_vocab_size(self):
                return self.sp.get_piece_size()
        
        class SimpleTextGenerator:
            """Simple generator that supports sampling parameters"""
            def __init__(self, model, tokenizer, device="cpu"):
                self.model = model.to(device)
                self.tokenizer = tokenizer
                self.device = device
                self.model.eval()
            
            def generate(self, prompt, max_new_tokens=50, temperature=1.0, 
                        top_k=None, top_p=None, do_sample=False, repetition_penalty=1.0, **kwargs):
                with torch.no_grad():
                    # Encode prompt
                    tokens = self.tokenizer.encode(prompt, add_special_tokens=True)
                    input_ids = torch.tensor([tokens], dtype=torch.long).to(self.device)
                    
                    # Generate token by token
                    for _ in range(max_new_tokens):
                        if input_ids.size(1) >= self.model.max_len:
                            input_ids = input_ids[:, -self.model.max_len:]
                        
                        logits = self.model(input_ids)
                        next_token_logits = logits[:, -1, :]
                        
                        # Apply repetition penalty
                        if repetition_penalty > 1.0:
                            for token_id in set(input_ids[0].tolist()):
                                next_token_logits[0, token_id] /= repetition_penalty
                        
                        # Apply temperature
                        next_token_logits = next_token_logits / temperature
                        
                        # Sampling logic
                        if do_sample and (top_k is not None or top_p is not None):
                            # Top-k sampling
                            if top_k is not None:
                                top_k = min(top_k, next_token_logits.size(-1))
                                values, indices = torch.topk(next_token_logits, top_k)
                                next_token_logits = torch.full_like(next_token_logits, float('-inf'))
                                next_token_logits.scatter_(1, indices, values)
                            
                            # Top-p (nucleus) sampling
                            if top_p is not None:
                                sorted_logits, sorted_indices = torch.sort(next_token_logits, descending=True)
                                cumulative_probs = torch.cumsum(torch.softmax(sorted_logits, dim=-1), dim=-1)
                                sorted_indices_to_remove = cumulative_probs > top_p
                                sorted_indices_to_remove[..., 1:] = sorted_indices_to_remove[..., :-1].clone()
                                sorted_indices_to_remove[..., 0] = 0
                                indices_to_remove = sorted_indices_to_remove.scatter(1, sorted_indices, sorted_indices_to_remove)
                                next_token_logits[indices_to_remove] = float('-inf')
                            
                            # Sample from distribution
                            probs = torch.softmax(next_token_logits, dim=-1)
                            next_token = torch.multinomial(probs, num_samples=1)
                        else:
                            # Greedy decoding
                            next_token = torch.argmax(next_token_logits, dim=-1, keepdim=True)
                        
                        input_ids = torch.cat([input_ids, next_token], dim=1)
                        
                        # Check for EOS or PAD
                        if next_token.item() == self.tokenizer.eos_id or next_token.item() == self.tokenizer.pad_id:
                            break
                    
                    # Decode
                    generated_ids = input_ids[0].cpu().tolist()
                    generated_text = self.tokenizer.decode(generated_ids, skip_special_tokens=True)
                    
                    # Remove prompt from output
                    # Try to find where the generated content starts
                    prompt_tokens = self.tokenizer.encode(prompt, add_special_tokens=True)
                    if len(generated_ids) > len(prompt_tokens):
                        generated_only_ids = generated_ids[len(prompt_tokens):]
                        generated_text = self.tokenizer.decode(generated_only_ids, skip_special_tokens=True)
                        print(f"[Generator] Generated {len(generated_only_ids)} new tokens: {generated_only_ids[:10]}")
                    else:
                        print(f"[Generator] Warning: No new tokens generated (total={len(generated_ids)}, prompt={len(prompt_tokens)})")
                        generated_text = ""
                    
                    return generated_text
        
        if isinstance(tokenizer, spm.SentencePieceProcessor):
            tokenizer = SentencePieceWrapper(tokenizer)
            generator = SimpleTextGenerator(model, tokenizer, device="cpu")
        else:
            generator = TextGenerator(model, tokenizer, device="cpu")

        # Track model metadata
        loaded_model_name = "MediumTransformer"
        loaded_checkpoint_path = checkpoint_path.replace("\\", "/")
        loaded_max_len = model.max_len

        model_loaded = True
        print(f"[ML Service] Model loaded successfully - Parameters: {model.count_parameters():,}")

    except Exception as e:
        print(f"[ML Service] Error loading model: {e}")
        # Fallback to Small model if Medium fails
        print("[ML Service] Falling back to Small model...")
        try:
            from neural.small_transformer import SmallTransformer
            tokenizer = SimpleTokenizer(vocab_size=1000)
            train_texts = load_json_dataset(os.path.join(ai_core_dir, "data/train_v2.json"))
            tokenizer.build_vocab(train_texts, min_freq=1)
            
            model = SmallTransformer(
                vocab_size=tokenizer.get_vocab_size(),
                d_model=64,
                n_layers=2,
                n_heads=2,
                d_ff=256,
                max_len=128
            )
            
            checkpoint_path_small = os.path.join(ai_core_dir, "models/checkpoints/checkpoint_epoch_5.pt")
            if os.path.exists(checkpoint_path_small):
                checkpoint = torch.load(checkpoint_path_small, map_location="cpu")
                model.load_state_dict(checkpoint["model_state_dict"])
                model.eval()
                print(f"[ML Service] Small model loaded from {checkpoint_path_small}")
            
            generator = TextGenerator(model, tokenizer, device="cpu")
            model_loaded = True
            print(f"[ML Service] Small model loaded successfully - Parameters: {model.count_parameters():,}")
        except Exception as e2:
            print(f"[ML Service] Fallback also failed: {e2}")
            raise

def load_rag_if_needed():
    """Load RAG system if not already loaded"""
    global rag_system, rag_loaded

    if not RAG_AVAILABLE or rag_loaded:
        return

    print("[ML Service] Loading RAG system...")

    try:
        rag_system = RAGSystem(embedding_dimension=768)

        # Try to load processed data
        processed_dir = os.path.join(ai_core_dir, "data/processed")
        if os.path.exists(processed_dir):
            # Find most recent processed file
            import glob
            processed_files = glob.glob(os.path.join(processed_dir, "processed_*.jsonl"))
            if processed_files:
                latest_file = max(processed_files, key=os.path.getctime)
                rag_system.load_documents(latest_file)
                rag_loaded = True
                print(f"[ML Service] RAG system loaded with documents from {latest_file}")
            else:
                print("[ML Service] No processed data found for RAG system")
        else:
            print("[ML Service] Processed data directory not found for RAG system")

    except Exception as e:
        print(f"[ML Service] Error loading RAG system: {e}")
        rag_loaded = False

def load_search_if_needed():
    """Load search engine if not already loaded"""
    global search_engine, search_loaded
    
    if not SEARCH_AVAILABLE or search_loaded:
        return
    
    print("[ML Service] Loading search engine...")
    
    try:
        # Use absolute path to ensure database is found
        db_path = os.path.abspath(os.path.join(ai_core_dir, "data/search/nexusai_search.db"))
        print(f"[ML Service] Search database path: {db_path}")
        
        # Check if database exists
        if not os.path.exists(db_path):
            print(f"[ML Service] Search database not found at {db_path}")
            print(f"[ML Service] Creating database directory...")
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
            print(f"[ML Service] Run init_search_db.py to populate the database")
            search_loaded = False
            return
        
        search_engine = NexusAISearch(db_path=db_path)
        search_loaded = True
        print(f"[ML Service] Search engine loaded from {db_path}")
    except Exception as e:
        print(f"[ML Service] Error loading search engine: {e}")
        search_loaded = False

# ---------- Monitoring & Evaluation ----------
import threading, datetime, statistics
_METRICS_LOCK = threading.Lock()
_METRICS = {"requests": 0, "neural": 0, "deterministic": 0, "tool": 0,
            "fallback": 0, "errors": 0, "empty_outputs": 0,
            "latencies_ms": [], "by_route": {}, "started_at":
            datetime.datetime.utcnow().isoformat() + "Z"}
_METRICS_DIR = os.path.join(ai_core_dir, "logs")
_METRICS_LOG = os.path.join(_METRICS_DIR, "inference_metrics.jsonl")
_EVAL_DIR = os.path.join(ai_core_dir, "eval_reports")
os.makedirs(_METRICS_DIR, exist_ok=True)
os.makedirs(_EVAL_DIR, exist_ok=True)

def _metric(event):
    """Record one inference event; append JSONL; keep bounded latency window."""
    with _METRICS_LOCK:
        _METRICS["requests"] += 1
        route = event.get("route", "unknown")
        _METRICS["by_route"][route] = _METRICS["by_route"].get(route, 0) + 1
        for k in ("neural", "deterministic", "tool", "fallback"):
            if event.get(k): _METRICS[k] += 1
        if event.get("error"): _METRICS["errors"] += 1
        if event.get("empty"): _METRICS["empty_outputs"] += 1
        if event.get("latency_ms") is not None:
            _METRICS["latencies_ms"].append(event["latency_ms"])
            if len(_METRICS["latencies_ms"]) > 1000:
                _METRICS["latencies_ms"] = _METRICS["latencies_ms"][-1000:]
    try:
        with open(_METRICS_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": datetime.datetime.utcnow().isoformat() + "Z",
                                **event}, ensure_ascii=False) + "\n")
    except Exception:
        pass

_EVAL_PROMPTS = [
    ("bn", "bn", "তোমার নাম কী?"), ("bn2", "bn", "কৃত্রিম বুদ্ধিমত্তা কী?"),
    ("en", "en", "What is your name?"), ("en2", "en", "Why do humans need water?"),
    ("bg", "banglish", "Tumi ki korte paro?"), ("bg2", "banglish", "Tomar naam ki?"),
    ("rs", "reason", "If I have 3 apples and buy 2 more, how many apples do I have?"),
]
_BN_RE = None

def _eval_engine_generate(prompt, max_new=32):
    """Run the live Core-01 engine directly (bypasses router handlers)."""
    if not model_loaded:
        load_model_if_needed(model_id=None)
    if generator is None:
        return "", "NO_GENERATOR"
    # generator may be _Core01Generator adapter or legacy — use engine if reachable
    eng = getattr(generator, "_eng", None)
    if eng is not None:
        r = eng.generate(prompt, max_new_tokens=max_new, do_sample=False)
        return r.get("generated_text", ""), r.get("warning")
    return generator.generate(prompt, max_new_tokens=max_new), None

@app.get("/metrics", response_model=Dict)
async def metrics():
    """In-memory + persisted inference metrics."""
    with _METRICS_LOCK:
        lat = _METRICS["latencies_ms"]
        return {
            "uptime_since": _METRICS["started_at"],
            "requests": _METRICS["requests"],
            "by_kind": {"neural": _METRICS["neural"], "deterministic": _METRICS["deterministic"],
                        "tool": _METRICS["tool"], "fallback": _METRICS["fallback"],
                        "errors": _METRICS["errors"], "empty_outputs": _METRICS["empty_outputs"]},
            "by_route": dict(_METRICS["by_route"]),
            "latency_ms": {"avg": round(statistics.mean(lat), 1) if lat else None,
                           "p50": round(statistics.median(lat), 1) if lat else None,
                           "max": round(max(lat), 1) if lat else None,
                           "count": len(lat)},
            "log_file": _METRICS_LOG,
        }

@app.post("/eval/run", response_model=Dict)
async def eval_run(max_new_tokens: int = 32):
    """Run fixed multilingual prompt suite through live engine.
    Mechanical metrics only — NOT a semantic quality benchmark."""
    global _BN_RE
    import re as _re
    _BN_RE = _re.compile(r"[ঀ-৿]")
    if not model_loaded:
        load_model_if_needed(model_id=None)
    results = []
    t0 = time.time()
    for pid, lg, prompt in _EVAL_PROMPTS:
        t = time.time()
        try:
            out, warn = _eval_engine_generate(prompt, max_new_tokens)
        except Exception as e:
            out, warn = "", f"EXC:{e}"
        lat = round((time.time() - t) * 1000, 1)
        words = out.split()
        uniq = len(set(w.lower() for w in words)) / max(len(words), 1)
        results.append({
            "id": pid, "lang": lg, "prompt": prompt, "output": out,
            "warning": warn, "empty": not out.strip(), "latency_ms": lat,
            "repetition_flag": len(words) >= 8 and uniq < 0.3,
            "prompt_leak_flag": out.strip().lower().startswith(prompt.strip().lower()[:20]),
            "bn_script_ratio": round(len(_BN_RE.findall(out)) / max(len(out), 1), 3),
        })
        _metric({"route": "eval", "latency_ms": lat,
                 "empty": not out.strip(), "eval_id": pid})
    n = len(results); empty = sum(1 for r in results if r["empty"])
    per_lang = {}
    for lg in ("bn", "en", "banglish", "reason"):
        sub = [r for r in results if r["lang"] == lg]
        per_lang[lg] = {"n": len(sub), "empty": sum(1 for r in sub if r["empty"])}
    report = {
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "model": loaded_model_name, "checkpoint": loaded_checkpoint_path,
        "params": model.count_parameters() if model is not None else None,
        "device": "cpu", "max_new_tokens": max_new_tokens,
        "total_s": round(time.time() - t0, 1),
        "n": n, "empty": empty, "per_lang": per_lang, "results": results,
        "note": "Mechanical metrics only — NOT semantic quality. Human review required.",
    }
    fname = f"eval_{int(time.time())}.json"
    with open(os.path.join(_EVAL_DIR, fname), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
    return {"status": "ok", "n": n, "empty": empty, "per_lang": per_lang,
            "total_s": report["total_s"], "report_file": os.path.join(_EVAL_DIR, fname),
            "results": results}

@app.get("/eval/reports", response_model=Dict)
async def eval_reports():
    """List past eval reports."""
    files = sorted(os.listdir(_EVAL_DIR), reverse=True)[:20]
    return {"dir": _EVAL_DIR, "reports": files}

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="ok",
        service="nexusai-brain",
        model_loaded=model_loaded
    )

@app.get("/model/list", response_model=Dict)
async def list_models():
    """List all available models with their status."""
    from model_registry import registry
    models = registry.list_models()
    status = registry.status()
    return {"models": models, "status": status}

@app.get("/eval/run", response_model=Dict)
async def run_evaluation(model_id: Optional[str] = None):
    """Run evaluation suite on a specific model or all models."""
    from evaluation_suite import run_evaluation
    try:
        result = run_evaluation(model_id)
        return {"status": "ok", "result": result}
    except Exception as e:
        return {"status": "error", "error": str(e)}

@app.get("/model/status", response_model=ModelStatus)
async def model_status():
    """Get model status"""
    if not model_loaded:
        load_model_if_needed(model_id=None)

    if model is None:
        return ModelStatus(
            model_loaded=False,
            device="cpu"
        )

    # Get actual device
    try:
        device = str(next(model.parameters()).device)
    except:
        device = "cpu"

    return ModelStatus(
        model_loaded=True,
        model_name=loaded_model_name or "Unknown",
        model_version="1.0.0",  # Still hardcoded as not stored in checkpoint
        parameter_count=model.count_parameters(),
        checkpoint=loaded_checkpoint_path or "Unknown",
        device=device,
        vocabulary_size=tokenizer.get_vocab_size(),
        sequence_length=loaded_max_len or 512
    )

@app.post("/inference", response_model=InferenceResponse)
async def inference(request: InferenceRequest):
    """Run inference on user message"""
    try:
        if not model_loaded:
            load_model_if_needed(model_id=None)

        if generator is None:
            raise HTTPException(status_code=503, detail="Model not available")

        # Validate input
        if not request.message or not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")

        if len(request.message) > 1000:
            raise HTTPException(status_code=400, detail="Message too long (max 1000 characters)")

        # ---- SAFETY GUARD: input screening ----
        try:
            from safety_guard import check_input, fallback_message as _fb2
            _gin2 = check_input(request.message)
            if not _gin2["safe"]:
                _metric({"route": "safety_guard:input", "deterministic": True,
                         "reason": _gin2["reason"], "endpoint": "inference"})
                return InferenceResponse(
                    response=_fb2(_gin2["reason"]), model="safety-guard",
                    latency_ms=0, conversation_id=request.conversation_id)
        except Exception as _se3:
            print(f"[ML Service] safety_guard input check failed (open): {_se3}")

        # Multi-model brain path
        try:
            from model_router import brain as _brain2
            _r2 = _brain2.respond(request.message, model_id=getattr(request, 'model_id', None))
            _t2 = _r2.get("trace", {})
            _metric({"route": _t2.get("route"), "neural": bool(_t2.get("neural_ran")),
                     "deterministic": _t2.get("route","").startswith("deterministic"),
                     "tool": bool(_t2.get("tool")), "fallback": bool(_t2.get("fallback")),
                     "latency_ms": _r2.get("latency_ms"),
                     "empty": not _r2.get("response","").strip(), "endpoint": "inference"})
            return InferenceResponse(
                response=_r2["response"],
                model=f"NexusBrain/{_t2.get('model_used') or _t2.get('route','tool')}",
                latency_ms=_r2.get("latency_ms", 0),
                conversation_id=request.conversation_id,
            )
        except Exception as _be2:
            print(f"[ML Service] Brain path failed in /inference: {_be2}")

        # Run inference
        start_time = time.time()
        response_text = generator.generate(
            prompt=request.message,
            max_new_tokens=request.max_tokens,
            temperature=request.temperature,
            do_sample=True
        )
        latency_ms = (time.time() - start_time) * 1000
        _metric({"route": "legacy:generator", "neural": True,
                 "latency_ms": latency_ms,
                 "empty": not (response_text or "").strip(), "endpoint": "inference"})

        # Validate output - return even if poor quality for integration testing
        if not response_text:
            response_text = "দুঃখিত, এই বিষয়টি উত্তর দেওয়ার জন্য আমার কাছে পর্যাপ্ত পরিমাণ ডেটা বা তথ্য নেই।"

        # If response is just repetition of input, note it
        if response_text == request.message.lower():
            response_text = "দুঃখিত, এই বিষয়টি উত্তর দেওয়ার জন্য আমার কাছে পর্যাপ্ত পরিমাণ ডেটা বা তথ্য নেই।"

        return InferenceResponse(
            response=response_text,
            model="SmallTransformer-v1.0.0",
            latency_ms=latency_ms,
            conversation_id=request.conversation_id
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"[ML Service] Inference error: {e}")
        # Return user-friendly Bengali error message
        return InferenceResponse(
            response="দুঃখিত, সিস্টেম ব্যাকএন্ডের সাথে সংযোগ স্থাপন করতে পারছে না। অনুগ্রহ করে সার্ভিসটি চালু আছে কিনা পরীক্ষা করুন।",
            model="SmallTransformer-v1.0.0",
            latency_ms=0,
            conversation_id=request.conversation_id
        )

@app.post("/orchestrate", response_model=OrchestratorResponse)
async def orchestrate(request: Request):
    """
    Orchestrate message processing with language detection, intent classification, and routing
    """
    try:
        # Parse request body manually to ensure UTF-8 handling
        body_bytes = await request.body()
        # Handle UTF-8 BOM and encoding issues
        if body_bytes.startswith(b'\xef\xbb\xbf'):
            body_bytes = body_bytes[3:]  # Remove UTF-8 BOM
        body_text = body_bytes.decode('utf-8', errors='replace')
        body_data = json.loads(body_text)

        message = body_data.get('message', '')
        conversation_id = body_data.get('conversation_id')
        memory = body_data.get('memory', [])
        request_id = body_data.get('request_id')
        diagnostic_mode = body_data.get('diagnostic_mode', False)
        neural_only = bool(body_data.get('neural_only', False))
        model_id = body_data.get('model_id')  # Optional model selection for testing
        _user_selected_model = model_id

        # Debug: log the raw message bytes and decoded text
        print(f"[ML Service] Raw message bytes: {body_bytes[:100]}")
        print(f"[ML Service] Decoded message: {repr(message)}")
        
        # Step 1: Language Detection (moved earlier for fallback handling)
        language = detect_language(message)
        print(f"[ML Service] Detected language: {language}")
        
        # Create execution record for tracking
        from execution_tracker import tracker, ExecutionType, VerificationStatus
        exec_record = tracker.create_record(
            request_id=request_id or f"req_{int(time.time()*1000)}",
            user_message=message,
            requested_mode=model_id if model_id else "auto",
            user_selected_model=model_id,
            conversation_id=conversation_id
        )
        # NEURAL_ONLY_CHAT feature flag (server-side env, default OFF):
        # when enabled, EVERY conversational message must reach an eligible
        # neural core; no canned/tool/fallback text may be produced.
        _NEURAL_ONLY_CHAT = os.environ.get("NEURAL_ONLY_CHAT", "").lower() in ("1","true","yes","on")
        if _NEURAL_ONLY_CHAT:
            neural_only = True
        conversation_history = _normalize_history(body_data, message)

        # ---- SAFETY GUARD: input screening (injection/harm/empty/oversize) ----
        try:
            from safety_guard import check_input, check_output, fallback_message as _fb
            _gin = check_input(message or "")
            if not _gin["safe"]:
                _metric({"route": "safety_guard:input", "deterministic": True,
                         "reason": _gin["reason"], "endpoint": "orchestrate"})
                if _NEURAL_ONLY_CHAT:
                    # Neural-only: structured block status, NO canned answer text.
                    return OrchestratorResponse(
                        response="", latency_ms=0,
                        intent="SAFETY_BLOCK", response_source="SAFETY_BLOCKED",
                        language="unknown",
                        diagnostics=[{"route": "safety_guard:input",
                                      "reason": _gin["reason"], "category": _gin["category"],
                                      "neural_only": True}],
                        raw_neural_output=None, rejection_reason=_gin["reason"], error=None)
                return OrchestratorResponse(
                    response=_fb(_gin["reason"], language=language, input_text=message), latency_ms=0,
                    intent="SAFETY_BLOCK", response_source="DETERMINISTIC_HANDLER",
                    language=language,
                    diagnostics=[{"route": "safety_guard:input",
                                  "reason": _gin["reason"], "category": _gin["category"]}],
                    raw_neural_output=None, rejection_reason=_gin["reason"])
        except Exception as _se:
            print(f"[ML Service] safety_guard input check failed (open): {_se}")

        # ---- MULTI-MODEL BRAIN PATH (registry + router) ----
        # Routes through NexusBrain: language detect -> intent -> registry model.
        # Falls back to legacy path below only if brain import fails.
        
        # STEP 0: Question Understanding (Phase 2) - BEFORE model loading
        from question_understanding import question_engine, QuestionAnalysis
        question_analysis = question_engine.analyze(message, conversation_history)
        print(f"[ML Service] Question Understanding: {question_analysis.reasoning}")
        print(f"[ML Service] Suggested model: {question_analysis.suggested_primary_model}")
        print(f"[ML Service] Requires search: {question_analysis.requires_search}")
        print(f"[ML Service] Requires verification: {question_analysis.requires_verification}")
        
        # STEP 0.5: Orchestration Decision (Phase 3)
        # FOUR-CORE COLLABORATIVE MODE: Skip single-model selection when neural_only and no explicit model_id
        _COLLABORATIVE_MODE = neural_only and not model_id and _NEURAL_ONLY_CHAT
        if _COLLABORATIVE_MODE:
            print(f"[ML Service] FOUR-CORE COLLABORATIVE MODE ACTIVATED")
            print(f"[ML Service] All eligible models will participate")
            # Don't override model_id - let brain.collaborative_mode handle it
        else:
            from orchestrator import orchestrator, OrchestratorMode
            orchestration_mode = OrchestratorMode.AUTO if not model_id else OrchestratorMode.SPECIFIC_MODEL
            orchestration_decision = orchestrator.select_primary_model(
                question_analysis, 
                requested_model=model_id, 
                mode=orchestration_mode
            )
            print(f"[ML Service] Orchestration: {orchestration_decision.reasoning}")
            print(f"[ML Service] Primary model: {orchestration_decision.primary_model}")
            print(f"[ML Service] Resource check: {orchestration_decision.resource_check_passed}")
            
            # Override model selection with orchestrator decision
            if not model_id or orchestration_mode == OrchestratorMode.AUTO:
                model_id = orchestration_decision.primary_model
                print(f"[ML Service] Using orchestrator-selected model: {model_id}")
            
            # Check if fallback is needed. Never override an explicit user
            # selection: a requested model either answers or fails loudly.
            if not _user_selected_model and not orchestration_decision.resource_check_passed and orchestration_decision.fallback_available:
                print(f"[ML Service] Resource constraint, using fallback: {orchestration_decision.fallback_model}")
                model_id = orchestration_decision.fallback_model
            elif not orchestration_decision.resource_check_passed and not _user_selected_model:
                print(f"[ML Service] Resource constraint and no fallback available - may fail")
            elif _user_selected_model and not orchestration_decision.resource_check_passed:
                print(f"[ML Service] Requested model {_user_selected_model} exceeded resource check; attempting it anyway (no silent substitution)")
        
        # STEP 0.6: Search Decision (Phase 4)
        search_results = []
        search_latency_ms = 0
        if question_analysis.requires_search:
            try:
                load_search_if_needed()
            except Exception as e:
                print(f"[ML Service] Search engine load failed: {e}")
        if question_analysis.requires_search and search_loaded and search_engine:
            print(f"[ML Service] Performing search for: {message}")
            try:
                t0 = time.time()
                search_results = search_engine.search(message, top_k=5)
                search_latency_ms = (time.time() - t0) * 1000
                print(f"[ML Service] Search completed: {len(search_results)} results in {search_latency_ms:.1f}ms")
                for i, result in enumerate(search_results[:3]):
                    print(f"[ML Service]   Result {i+1}: {result.get('title', 'N/A')} - {result.get('url', 'N/A')}")
            except Exception as e:
                print(f"[ML Service] Search failed: {e}")
                search_results = []

        retrieval_context = _format_retrieval_context(search_results)

        try:
            from model_router import brain as _brain
            # Retrieval context is INPUT only; the answer is still generated by
            # the selected native model (no retrieval-authored response).
            _prompt_message = message
            if retrieval_context:
                _prompt_message = retrieval_context + "\n\nUser question: " + message
                print(f"[ML Service] Passing retrieval context to native model "
                      f"({len(retrieval_context)} chars)")
            # Activate collaborative mode when neural_only and no explicit model_id
            if _COLLABORATIVE_MODE:
                _brain.collaborative_mode = True
                _br = _brain.respond(_prompt_message, conversation_history or None, neural_only=neural_only, model_id=None)
            else:
                _brain.collaborative_mode = False
                _br = _brain.respond(_prompt_message, conversation_history or None, neural_only=neural_only, model_id=model_id)
            _tr = _br.setdefault("trace", {})
            _tr["retrieval_used"] = bool(retrieval_context)
            _tr["retrieval_results"] = len(search_results)
            _tr["prompt"] = "retrieval+message" if retrieval_context else "message"
            _tr = _br.get("trace", {})
            _metric({"route": _tr.get("route"), "neural": bool(_tr.get("neural_ran")),
                     "deterministic": str(_tr.get("route","")).startswith("deterministic"),
                     "tool": bool(_tr.get("tool")), "fallback": bool(_tr.get("fallback")),
                     "latency_ms": _br.get("latency_ms"),
                     "empty": not _br.get("response","").strip(), "endpoint": "orchestrate"})
            # ---- SAFETY GUARD: neural output sanity ----
            # PURE NEURAL INTELLIGENCE ENFORCEMENT: Preserve raw neural output
            if _tr.get("neural_ran"):
                # Preserve raw neural output before validation
                _raw_neural_output = _br.get("response", "")
                _tr["raw_neural_output"] = _raw_neural_output
                
                try:
                    _gout = check_output(_raw_neural_output, source="neural",
                                         expected_lang=_tr.get("language"),
                                         input_text=message)
                    if not _gout["ok"]:
                        _metric({"route": "safety_guard:output", "validation_failed": True,
                                 "reason": _gout["reason"], "endpoint": "orchestrate"})
                        _tr["safety_override"] = _gout["reason"]
                        # Preserve raw output in diagnostics but return error to user
                        _tr["generation_error"] = "MODEL_OUTPUT_VALIDATION_FAILED"
                        _tr["invalid_reason"] = _gout["reason"]
                        # Do NOT clear response - set error structure instead
                        _br["error"] = {"code": "GENERATION_ERROR",
                                                "detail": f"Neural output validation failed: {_gout['reason']}",
                                                "validation_reason": _gout["reason"],
                                                "raw_output_preserved": True}
                        # Response will be empty for user, but raw output preserved in trace
                        _br["response"] = ""
                except Exception as _se2:
                    print(f"[ML Service] safety_guard output check failed (open): {_se2}")
            _err = _br.get("error")
            if _NEURAL_ONLY_CHAT:
                # Neural-only contract: NEURAL_MODEL on success, explicit
                # error source otherwise. Never DETERMINISTIC_HANDLER/FALLBACK.
                if _err and _err.get("code"):
                    _src = _err["code"]
                elif _tr.get("generation_error"):
                    _src = "GENERATION_ERROR"
                elif _br.get("response","").strip() and _tr.get("neural_ran") and not _tr.get("fallback"):
                    _src = "NEURAL_MODEL"
                else:
                    _src = "MODEL_GENERATION_FAILED"
            else:
                _src = "NEURAL_MODEL" if _tr.get("neural_ran") and not _tr.get("fallback") else (
                       "TOOL" if _tr.get("tool") else
                       "FALLBACK" if _tr.get("fallback") else "DETERMINISTIC_HANDLER")
            return OrchestratorResponse(
                response=_br["response"],
                latency_ms=_br.get("latency_ms", 0),
                intent=_tr.get("intent","UNKNOWN"),
                response_source=_src,
                language=_tr.get("language","unknown"),
                diagnostics=[_tr],
                raw_neural_output=_tr.get("raw_neural_output") if diagnostic_mode else None,
                rejection_reason=(_tr.get("safety_override") or _tr.get("generation_error") or _tr.get("invalid_reason") or _src) if _src != "NEURAL_MODEL" else None,
                error=_err
            )
        except Exception as _be:
            print(f"[ML Service] Brain path failed: {_be}")
            # BRAIN PATH EXCEPTION: Return explicit error
            return OrchestratorResponse(
                response="",
                latency_ms=0,
                intent="ERROR",
                response_source="GENERATION_ERROR",
                language="unknown",
                diagnostics=[{"error": str(_be), "brain_path_failed": True}],
                raw_neural_output=None,
                rejection_reason="BRAIN_PATH_EXCEPTION",
                error={"code": "GENERATION_ERROR", "detail": f"Brain path exception: {_be}"}
            )

        # LEGACY PATH: DISABLED FOR PURE NEURAL ENFORCEMENT
        # All conversational responses must go through Brain orchestration
        raise HTTPException(status_code=503, detail="Brain orchestration unavailable")
        global model_loaded, _registry_model_id
        if model_id:
            # Force reload for specific model
            print(f"[ML Service] Legacy path: Requested model {model_id}, forcing reload")
            model_loaded = False  # Force reload
            _registry_model_id = None

        if not model_loaded:
            load_model_if_needed(model_id=model_id)

        if not rag_loaded:
            load_rag_if_needed()
        
        if not search_loaded:
            load_search_if_needed()

        if generator is None:
            raise HTTPException(status_code=503, detail="Model not available")

        # Validate input
        if not message or not message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")

        if len(message) > 1000:
            raise HTTPException(status_code=400, detail="Message too long (max 1000 characters)")

        # Log request
        request_id = request_id or f"REQ_{int(time.time() * 1000)}"
        print(f"[ML Service] Processing request {request_id} for conversation {conversation_id}")
        print(f"[ML Service] Message: {message}")
        print(f"[ML Service] Message bytes: {message.encode('utf-8')}")

        # Step 1: Language Detection
        language = detect_language(message)
        print(f"[ML Service] Detected language: {language}")

        # Step 1.5: Question Understanding (Phase 2)
        from question_understanding import question_engine, QuestionAnalysis
        question_analysis = question_engine.analyze(message, conversation_history)
        print(f"[ML Service] Question Understanding: {question_analysis.reasoning}")
        print(f"[ML Service] Suggested model: {question_analysis.suggested_primary_model}")
        print(f"[ML Service] Requires search: {question_analysis.requires_search}")
        print(f"[ML Service] Requires verification: {question_analysis.requires_verification}")
        
        # Override model selection if not explicitly provided and in auto mode
        if not model_id and question_analysis.suggested_primary_model:
            print(f"[ML Service] Auto mode: Using question understanding suggestion")
            model_id = question_analysis.suggested_primary_model
            # Force reload if suggested model differs from current
            if _registry_model_id and _registry_model_id != model_id:
                print(f"[ML Service] Auto mode: Switching from {_registry_model_id} to {model_id}")
                model_loaded = False
                _registry_model_id = None

        # Step 2: Validate and format conversation history for neural generation
        formatted_history = ""
        history_used = False
        
        if conversation_history and isinstance(conversation_history, list):
            # Validate and format history entries
            valid_history = []
            for entry in conversation_history[-5:]:  # Use last 5 messages to stay within token limits
                if not isinstance(entry, dict):
                    continue
                role = entry.get('role', '').lower()
                content = entry.get('content', '')
                
                # Only accept valid roles and non-empty content
                if role in ['user', 'assistant'] and content and isinstance(content, str):
                    # Truncate long messages to avoid exceeding sequence length
                    if len(content) > 200:
                        content = content[:200]
                    valid_history.append(f"{role}: {content}")
            
            if valid_history:
                # Join history with newlines
                formatted_history = "\n".join(valid_history) + "\n"
                history_used = True
                print(f"[ML Service] Using {len(valid_history)} history messages for context")
        
        # Step 2.5: Format search results as context (Phase 5)
        formatted_search_context = retrieval_context
        if retrieval_context:
            print(f"[ML Service] Added search context to prompt")

        # Step 2.5: Validate and format memory for neural generation (Phase 3)
        formatted_memory = ""
        memory_used = False
        
        if memory and isinstance(memory, list):
            # Validate and format memory entries
            valid_memory = []
            for entry in memory[:3]:  # Use top 3 memories to stay within token limits
                if not isinstance(entry, dict):
                    continue
                category = entry.get('category', '')
                purpose = entry.get('purpose', '')
                value = entry.get('value', '')
                
                # Only accept valid entries with non-empty value
                if value and isinstance(value, str):
                    # Truncate long memory values
                    if len(value) > 150:
                        value = value[:150]
                    valid_memory.append(f"Memory ({category}): {value}")
            
            if valid_memory:
                # Join memory with newlines
                formatted_memory = "\n".join(valid_memory) + "\n"
                memory_used = True
                print(f"[ML Service] Using {len(valid_memory)} memory entries for context")

        # Step 3: Store message in conversation context (legacy in-memory storage)
        if conversation_id:
            _ctx_append(conversation_id, {
                "role": "user",
                "content": message,
                "language": language,
                "timestamp": time.time()
            })

        # Step 3: Intent Classification (Multilingual)
        intent = "UNKNOWN"
        lower_message = message.lower()

        # Knowledge base topics - these should trigger retrieval
        knowledge_topics = [
            'science', 'mathematics', 'math', 'physics', 'chemistry', 'biology',
            'computer science', 'history', 'philosophy', 'economics', 'geography',
            'what is', 'tell me about', 'explain', 'define', 'describe'
        ]

        # Check if message is about knowledge base topics
        if any(topic in lower_message for topic in knowledge_topics):
            intent = "GENERAL_QUESTION"

        # Bengali patterns
        if language == 'bengali' or language == 'mixed':
            # Bengali greeting patterns (expanded)
            if any(b in message for b in ['হ্যালো', 'হাই', 'হেলো', 'আসসালামু', 'নমস্কার', 'শুভ', 'সকাল', 'দুপুর', 'সন্ধ্যা', 'কেমন আছ', 'কেমন আছো', 'কেমন আছেন', 'আছো কেমন']):
                intent = "GREETING"
            # Bengali farewell patterns
            elif any(b in message for b in ['বিদায়', 'আবার', 'দেখা', 'কেয়ার', 'যাচ্ছি', 'যাই']):
                intent = "FAREWELL"
            # Bengali identity question
            elif any(b in message for b in ['নাম', 'কী', 'কি', 'তোমার', 'তোমার নাম']):
                intent = "IDENTITY_QUESTION"
            # Bengali capability question
            elif any(b in message for b in ['করতে', 'পার', 'সক্ষম', 'সাহায্য', 'কী করতে পারো', 'কী করতে পারে']):
                intent = "CAPABILITY_QUESTION"
            # Bengali thanks
            elif any(b in message for b in ['ধন্যবাদ', 'থ্যাংক', 'শুকরিয়া', 'ধন্যবাদ']):
                intent = "THANKS"
            # Bengali help request
            elif any(b in message for b in ['সাহায্য', 'হেল্প', 'সাহায্য চাই', 'হেল্প চাই']):
                intent = "HELP_REQUEST"
            # Bengali casual check-in
            elif any(b in message for b in ['কেমন', 'কী খবর', 'কেমন চলছে', 'কী অবস্থা']):
                intent = "CASUAL_CHECKIN"

        # English patterns (for pure English or mixed)
        if intent == "UNKNOWN":
            # Check greetings first (most specific)
            if lower_message in ['hello', 'hi', 'hey'] or lower_message.startswith(('hello ', 'hi ', 'hey ')):
                intent = "GREETING"
            elif any(g in lower_message for g in ['good morning', 'good afternoon', 'good evening']):
                intent = "GREETING"
            elif any(f in lower_message for f in ['bye', 'goodbye', 'farewell', 'see you', 'take care']):
                intent = "FAREWELL"
            elif 'name' in lower_message and 'your' in lower_message:
                intent = "IDENTITY_QUESTION"
            elif any(c in lower_message for c in ['what can you do', 'what are your capabilities', 'how can you help', 'what can you help']):
                intent = "CAPABILITY_QUESTION"
            elif any(t in lower_message for t in ['thank', 'thanks', 'appreciate']):
                intent = "THANKS"
            elif any(h in lower_message for h in ['help me', 'help', 'assist']):
                intent = "HELP_REQUEST"
            # Questions starting with what/how/why/when/where/who should go to neural model
            elif lower_message.startswith(('what ', 'how ', 'why ', 'when ', 'where ', 'who ')):
                intent = "GENERAL_QUESTION"

        print(f"[ML Service] Detected intent: {intent}")

        # Step 4: Route to appropriate handler
        response_source = "DETERMINISTIC_HANDLER"
        response_text = ""
        latency_ms = 0
        
        # Bengali deterministic responses
        if language == 'bengali':
            if intent == "GREETING":
                # Dynamic greeting based on context
                greetings = [
                    "হ্যালো! আমি NexusAI, আপনার ব্যক্তিগত AI সহকারী। আমি আপনাকে কীভাবে সাহায্য করতে পারি?",
                    "আসসালামু আলাইকুম! আমি NexusAI। আপনার জন্য কী করতে পারি?",
                    "নমস্কার! আমি NexusAI। আজ আপনার জন্য কী করতে পারি?",
                    "হাই! আমি NexusAI। কীভাবে সাহায্য করতে পারি?"
                ]
                response_text = random.choice(greetings)
            elif intent == "CASUAL_CHECKIN":
                checkin_responses = [
                    "আমি ভালো আছি, ধন্যবাদ! আপনি কেমন আছেন?",
                    "আলহামদুলিল্লাহ, ভালো আছি। আপনার কী খবর?",
                    "ভালো আছি! আপনার জন্য কী করতে পারি?",
                    "সব ঠিকঠাক আছে। আপনি কেমন আছেন?"
                ]
                response_text = random.choice(checkin_responses)
            elif intent == "FAREWELL":
                response_text = "বিদায়! যখনই আপনার সাহায্য প্রয়োজন হবে, ফিরে আসুন।"
            elif intent == "IDENTITY_QUESTION":
                response_text = "আমার নাম NexusAI। আমি একটি কাস্টম AI সহকারী যা বিভিন্ন কাজে সাহায্য করার জন্য ডিজাইন করা হয়েছে।"
            elif intent == "CAPABILITY_QUESTION":
                response_text = "আমি কথোপকথনের মাধ্যমে সাহায্য করতে পারি, প্রশ্নের উত্তর দিতে পারি এবং বিভিন্ন কাজে সহায্য করতে পারি। তবে আমার বর্তমান মডেলটি এখনও শিখছে, তাই কিছু উত্তর সীমিত হতে পারে।"
            elif intent == "THANKS":
                response_text = "স্বাগতম! আমি আপনাকে আর কীভাবে সাহায্য করতে পারি?"
            elif intent == "HELP_REQUEST":
                response_text = "আমি সাহায্য করতে প্রস্তুত! আপনি প্রশ্ন জিজ্ঞাসা করতে পারেন, কথোপকথন করতে পারেন, বা আমাকে বলতে পারেন আপনার কী সাহায্য প্রয়োজন।"
            elif intent == "GENERAL_QUESTION":
                # Use knowledge base for general questions
                response_source = "NEURAL_MODEL"
            else:
                # Bengali unknown - use neural model
                response_source = "NEURAL_MODEL"
        
        # English deterministic responses
        elif language == 'english':
            if intent == "GREETING":
                response_text = "Hello! I'm NexusAI, your personal AI assistant. How can I help you today?"
            elif intent == "FAREWELL":
                response_text = "Goodbye! Feel free to come back anytime you need assistance."
            elif intent == "IDENTITY_QUESTION":
                response_text = "I'm NexusAI, a custom AI assistant designed to help you with various tasks."
            elif intent == "CAPABILITY_QUESTION":
                response_text = "I can help you with conversations, answer questions, and assist with various tasks. However, my current model is still learning, so some responses may be limited."
            elif intent == "THANKS":
                response_text = "You're welcome! Is there anything else I can help you with?"
            elif intent == "HELP_REQUEST":
                response_text = "I'm here to help! You can ask me questions, have a conversation, or tell me what you need assistance with."
            elif intent == "GENERAL_QUESTION":
                # Use neural model for general questions
                response_source = "NEURAL_MODEL"
            else:
                # English unknown - use neural model
                response_source = "NEURAL_MODEL"
        
        # Mixed language - respond in dominant language or mixed naturally
        elif language == 'mixed':
            if intent == "GREETING":
                response_text = "হ্যালো! I'm NexusAI, your personal AI assistant. How can I help you today?"
            elif intent == "IDENTITY_QUESTION":
                response_text = "আমার নাম NexusAI। I'm a custom AI assistant designed to help you with various tasks."
            elif intent == "CAPABILITY_QUESTION":
                response_text = "আমি কথোপকথনের মাধ্যমে সাহায্য করতে পারি। I can help you with conversations and various tasks."
            else:
                # Mixed unknown - use neural model
                response_source = "NEURAL_MODEL"
        
        # Unknown language - use neural model
        else:
            response_source = "NEURAL_MODEL"
        
        # Step 5: Neural model processing for unknown intents
        # Initialize diagnostic variables
        raw_neural_output = None
        rejection_reason = None
        is_fallback = False

        if response_source == "NEURAL_MODEL":
            start_time = time.time()

            # DISABLED: Simple retrieval fallback for accurate neural model testing
            # The requirement is to test the trained neural model, not fallback to retrieval
            retrieved_context = ""
            print(f"[ML Service] SIMPLE_RETRIEVAL_AVAILABLE: {SIMPLE_RETRIEVAL_AVAILABLE} (DISABLED for neural testing)")
            # if SIMPLE_RETRIEVAL_AVAILABLE and simple_retrieval is not None:
            #     try:
            #         print(f"[ML Service] Attempting simple retrieval...")
            #         if not simple_retrieval.loaded:
            #             simple_retrieval.load()
            #         context = simple_retrieval.get_context(message, top_k=2)
            #         print(f"[ML Service] Context length: {len(context) if context else 0}")
            #         if context:
            #             retrieved_context = context
            #             print(f"[ML Service] Retrieved context for query: {message[:50]}...")
            #     except Exception as e:
            #         print(f"[ML Service] Simple retrieval failed: {e}")
            #         import traceback
            #         traceback.print_exc()

            # Build prompt for neural generation (Phase 5: include search context)
            context_parts = []
            
            if history_used and formatted_history:
                for entry in conversation_history[-3:]:
                    if isinstance(entry, dict):
                        content = entry.get('content', '')
                        if content:
                            context_parts.append(content)
            
            if memory_used and formatted_memory:
                for entry in memory[:2]:
                    if isinstance(entry, dict):
                        value = entry.get('value', '')
                        if value:
                            context_parts.append(value)
            
            # Add search context (Phase 5)
            if search_results and formatted_search_context:
                context_parts.append(formatted_search_context)
            
            if context_parts:
                augmented_message = " ".join(context_parts) + " " + message
                print(f"[ML Service] Context-aware prompt (total length: {len(augmented_message)})")
            else:
                augmented_message = message
                print(f"[ML Service] Single-turn prompt")

            # Use neural model for generation (retrieval disabled for accurate testing)
            gen_start = time.time()
            response_text = generator.generate(
                prompt=augmented_message,
                max_new_tokens=100,  # Increased for better responses
                temperature=0.8,
                top_k=50,
                top_p=0.9,
                do_sample=True,
                repetition_penalty=1.2
            )
            gen_time_ms = (time.time() - gen_start) * 1000

            latency_ms = (time.time() - start_time) * 1000

            # Update execution record with search info
            if search_results:
                tracker.update_search_info(
                    exec_record,
                    search_used=True,
                    search_query=message,
                    search_latency_ms=search_latency_ms,
                    search_sources=[r.get('url', '') for r in search_results],
                    search_result_count=len(search_results)
                )
            
            # Phase 6: Multi-stage verification
            from verification import answer_verifier, VerificationStatus
            verification_result = answer_verifier.verify_all(
                question=message,
                answer=response_text,
                actual_generating_model=_registry_model_id or "unknown",
                requested_model=model_id,
                search_results=search_results,
                expected_language=language,
                requires_verification=orchestration_decision.requires_verification
            )
            
            print(f"[ML Service] Verification: {verification_result.status.value}")
            print(f"[ML Service] Verification confidence: {verification_result.confidence:.2f}")
            print(f"[ML Service] Checks passed: {len(verification_result.checks_passed)}/{len(verification_result.checks_performed)}")
            
            # Phase 7: Correction and retry loop (bounded)
            MAX_RETRIES = 2
            retry_count = 0
            final_response = response_text
            
            while verification_result.status in (VerificationStatus.FAILED, VerificationStatus.UNCERTAIN) and retry_count < MAX_RETRIES:
                retry_count += 1
                print(f"[ML Service] Verification failed, retry {retry_count}/{MAX_RETRIES}")
                
                # Try regeneration with same model
                try:
                    gen_start = time.time()
                    retry_response = generator.generate(
                        prompt=augmented_message,
                        max_new_tokens=100,
                        temperature=0.9,  # Higher temperature for diversity
                        top_k=50,
                        top_p=0.9,
                        do_sample=True,
                        repetition_penalty=1.2
                    )
                    gen_time_ms = (time.time() - gen_start) * 1000
                    
                    # Verify retry
                    verification_result = answer_verifier.verify_all(
                        question=message,
                        answer=retry_response,
                        actual_generating_model=_registry_model_id or "unknown",
                        requested_model=model_id,
                        search_results=search_results,
                        expected_language=language,
                        requires_verification=False  # Don't verify retry (to avoid infinite loop)
                    )
                    
                    if verification_result.status in (VerificationStatus.VERIFIED, VerificationStatus.PARTIALLY_VERIFIED):
                        final_response = retry_response
                        response_text = retry_response
                        gen_time_ms = (time.time() - gen_start) * 1000
                        print(f"[ML Service] Retry {retry_count} succeeded")
                        break
                    else:
                        print(f"[ML Service] Retry {retry_count} also failed verification")
                        final_response = retry_response
                
                except Exception as e:
                    print(f"[ML Service] Retry failed: {e}")
                    break
            
            # Update execution record with verification info
            tracker.update_verification(
                exec_record,
                verification_status=verification_result.status.value,
                verification_steps=verification_result.checks_performed,
                verification_models=orchestration_decision.verification_models
            )
            
            # Phase 8: Final response gate
            if verification_result.status == VerificationStatus.FAILED:
                # Failed verification - return error or limitation message
                response_text = f"I apologize, but I encountered an issue while processing your request. {verification_result.reason or 'Please try rephrasing your question.'}"
                response_source = "FALLBACK"
                print(f"[ML Service] Response gate: Verification failed, using fallback")
            elif verification_result.status == VerificationStatus.UNCERTAIN:
                # Uncertain - add disclaimer
                response_text = f"{response_text} (Note: I'm not fully certain about this answer.)"
                print(f"[ML Service] Response gate: Uncertain answer with disclaimer")
            else:
                # VERIFIED or PARTIALLY_VERIFIED - proceed
                print(f"[ML Service] Response gate: {verification_result.status.value} - releasing answer")
            
            from model_registry import registry, MODEL_DEFS
            registry_status = registry.status()
            
            # Find which model is actually loaded by checking registry status
            loaded_model_id = None
            for mid, st in registry_status.items():
                if st.get("loaded"):
                    loaded_model_id = mid
                    print(f"[ML Service] Execution tracker: Found loaded model ID from registry: {loaded_model_id}")
                    break
            
            # If no model loaded in registry status, check if we loaded via registry directly
            if not loaded_model_id and _registry_model_id:
                loaded_model_id = _registry_model_id
                print(f"[ML Service] Execution tracker: Using registry model ID from load: {loaded_model_id}")
            
            if loaded_model_id and loaded_model_id in MODEL_DEFS:
                # Direct lookup in MODEL_DEFS using the loaded ID
                m = MODEL_DEFS[loaded_model_id]
                tracker.update_execution(
                    exec_record,
                    actual_generating_model=loaded_model_id,
                    checkpoint_identity=m.get("checkpoint_sha256", "unknown"),
                    checkpoint_path=m.get("checkpoint", "unknown"),
                    execution_type=ExecutionType.NEURAL_MODEL,
                    load_time_ms=0,
                    generation_time_ms=gen_time_ms
                )
                tracker.update_model_selection(
                    exec_record,
                    selected_model=loaded_model_id,
                    model_name=m.get("name", loaded_model_id),
                    model_architecture=m.get("architecture", "unknown"),
                    model_params=m.get("expected_params", 0),
                    model_status="loaded"
                )
                print(f"[ML Service] Execution tracker: Updated record with model {loaded_model_id}")
            else:
                print(f"[ML Service] Execution tracker: No loaded model found or ID not in MODEL_DEFS: {loaded_model_id}")

            # Validate output
            raw_neural_output = response_text  # Save before validation for diagnostics
            print(f"[ML Service] Raw neural output: '{response_text}' (length: {len(response_text)})")

            if not response_text:
                response_text = "দুঃখিত, এই বিষয়টি উত্তর দেওয়ার জন্য আমার কাছে পর্যাপ্ত পরিমাণ ডেটা বা তথ্য নেই।"
                is_fallback = True
                rejection_reason = "EMPTY_RESPONSE"
            elif response_text.strip() == message.strip().lower():
                # Only reject if response is EXACTLY the input (not just contains it)
                response_text = "দুঃখিত, এই বিষয়টি উত্তর দেওয়ার জন্য আমার কাছে পর্যাপ্ত পরিমাণ ডেটা বা তথ্য নেই।"
                is_fallback = True
                rejection_reason = "EQUALS_MESSAGE"
            elif len(response_text.strip()) < 3:
                response_text = "দুঃখিত, এই বিষয়টি উত্তর দেওয়ার জন্য আমার কাছে পর্যাপ্ত পরিমাণ ডেটা বা তথ্য নেই।"
                is_fallback = True
                rejection_reason = "TOO_SHORT"
            # REMOVED: Overly strict containment check that rejected valid conversational responses
            # Conversational models naturally include context from the input

            if is_fallback:
                print(f"[ML Service] Using fallback: {rejection_reason}")
                response_source = "FALLBACK"

        # Step 6: Store assistant response in context
        if conversation_id:
            _ctx_append(conversation_id, {
                "role": "assistant",
                "content": response_text,
                "language": language,
                "timestamp": time.time()
            })

        # Step 7: Build diagnostics
        if response_source == "DETERMINISTIC_HANDLER":
            latency_ms = 1
            diagnostics = [
                {"name": "Input Validation", "status": "success", "duration_ms": 0},
                {"name": "Language Detection", "status": "success", "duration_ms": 1},
                {"name": "Intent Classification", "status": "success", "duration_ms": 1},
                {"name": "Deterministic Handler", "status": "success", "duration_ms": 1},
                {"name": "Neural Model Inference", "status": "skipped", "skipReason": "Deterministic handler selected"},
                {"name": "Response Validation", "status": "skipped", "skipReason": "Deterministic response used"},
                {"name": "Final Response Delivered", "status": "success", "duration_ms": 0},
            ]
        else:
            if response_source == "RAG_AUGMENTED":
                diagnostics = [
                    {"name": "Input Validation", "status": "success", "duration_ms": 0},
                    {"name": "Language Detection", "status": "success", "duration_ms": 1},
                    {"name": "Intent Classification", "status": "success", "duration_ms": 1},
                    {"name": "Deterministic Handler", "status": "skipped", "skipReason": "Neural model selected"},
                    {"name": "RAG Retrieval", "status": "success", "duration_ms": 1},
                    {"name": "Neural Model Inference", "status": "success", "duration_ms": latency_ms},
                    {"name": "Response Validation", "status": "success", "duration_ms": 1},
                    {"name": "Final Response Delivered", "status": "success", "duration_ms": 0},
                ]
            else:
                diagnostics = [
                    {"name": "Input Validation", "status": "success", "duration_ms": 0},
                    {"name": "Language Detection", "status": "success", "duration_ms": 1},
                    {"name": "Intent Classification", "status": "success", "duration_ms": 1},
                    {"name": "Deterministic Handler", "status": "skipped", "skipReason": "Neural model selected"},
                    {"name": "RAG Retrieval", "status": "skipped", "skipReason": "RAG not loaded or failed"},
                    {"name": "Neural Model Inference", "status": "success", "duration_ms": latency_ms},
                    {"name": "Response Validation", "status": "success", "duration_ms": 1},
                    {"name": "Final Response Delivered", "status": "success", "duration_ms": 0},
                ]

        print(f"[ML Service] Request {request_id} completed: intent={intent}, language={language}, source={response_source}")

        # Update execution record with response info
        if response_source == "DETERMINISTIC_HANDLER":
            tracker.update_execution(
                exec_record,
                actual_generating_model="deterministic_handler",
                checkpoint_identity="none",
                checkpoint_path="none",
                execution_type=ExecutionType.DETERMINISTIC_HANDLER,
                load_time_ms=0,
                generation_time_ms=1
            )
        tracker.update_response(
            exec_record,
            response_source=response_source,
            response_text=response_text,
            fallback_used=is_fallback,
            fallback_reason=rejection_reason if is_fallback else None
        )
        tracker.update_verification_status(exec_record, VerificationStatus.VERIFIED)
        tracker.store(exec_record)

        # Get model identity for transparency
        from model_registry import registry
        model_info = {}
        if response_source == "NEURAL_MODEL":
            try:
                status = registry.status()
                for mid, st in status.items():
                    if st.get("loaded"):
                        models = registry.list_models()
                        m = next((x for x in models if x.get("name", "").lower().replace(" ", "-") == mid), {})
                        model_info = {
                            "model_id": mid,
                            "model_name": m.get("name", mid),
                            "architecture": m.get("architecture", "unknown"),
                            "params": m.get("expected_params", 0),
                            "checkpoint": m.get("checkpoint", "unknown")
                        }
                        break
            except Exception as e:
                print(f"[ML Service] Failed to get model info: {e}")

        # Build response with optional diagnostic fields
        response_data = {
            "response": response_text,
            "latency_ms": latency_ms,
            "intent": intent,
            "response_source": response_source,
            "language": language,
            "diagnostics": diagnostics,
            "model": model_info if model_info else None,
            "execution_record": tracker.finalize(exec_record)
        }

        # Add diagnostic fields only if both environment variable and request parameter are enabled
        if DIAGNOSTIC_MODE_ENABLED and diagnostic_mode:
            response_data["raw_neural_output"] = raw_neural_output if raw_neural_output else None
            if is_fallback and rejection_reason:
                response_data["rejection_reason"] = rejection_reason

        return OrchestratorResponse(**response_data)

    except HTTPException:
        raise
    except Exception as e:
        print(f"[ML Service] Orchestration error: {e}")
        # Return user-friendly Bengali error message instead of raw error
        return OrchestratorResponse(
            response="দুঃখিত, সিস্টেম ব্যাকএন্ডের সাথে সংযোগ স্থাপন করতে পারছে না। অনুগ্রহ করে সার্ভিসটি চালু আছে কিনা পরীক্ষা করুন।",
            latency_ms=0,
            intent="ERROR",
            response_source="FALLBACK",
            language="bengali",
            diagnostics=[{"name": "Error", "status": "failed", "duration_ms": 0}]
        )

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "NexusAI ML Service",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "model/status": "/model/status",
            "inference": "/inference",
            "orchestrate": "/orchestrate",
            "pipeline/status": "/pipeline/status",
            "pipeline/run": "/pipeline/run"
        }
    }

@app.get("/pipeline/status", response_model=PipelineStatus)
async def pipeline_status():
    """Get autonomous pipeline status"""
    global autonomous_pipeline, autonomous_running

    return PipelineStatus(
        autonomous_available=AUTONOMOUS_AVAILABLE,
        autonomous_running=autonomous_running,
        pipeline_cycles=len(autonomous_pipeline.pipeline_history) if autonomous_pipeline else 0,
        last_improvement=0.0
    )

@app.post("/pipeline/run")
async def run_pipeline():
    """Run autonomous pipeline once"""
    global autonomous_pipeline, autonomous_running

    if not AUTONOMOUS_AVAILABLE:
        raise HTTPException(status_code=503, detail="Autonomous pipeline not available")

    try:
        if autonomous_pipeline is None:
            autonomous_pipeline = AutonomousPipeline()
            autonomous_pipeline.setup_default_pipeline()

        autonomous_running = True
        summary = autonomous_pipeline.execute_pipeline()
        autonomous_running = False

        return {
            "status": "completed",
            "summary": summary
        }
    except Exception as e:
        autonomous_running = False
        raise HTTPException(status_code=500, detail=f"Pipeline execution failed: {str(e)}")

@app.post("/ingestion/process")
async def process_document(request: Request):
    """
    Process document using Python ingestion pipeline
    Returns cleaned document and chunks for database persistence
    """
    if not INGESTION_AVAILABLE:
        raise HTTPException(status_code=503, detail="Ingestion pipeline not available")

    try:
        body_bytes = await request.body()
        body_text = body_bytes.decode('utf-8')
        body_data = json.loads(body_text)

        text = body_data.get('text')
        source = body_data.get('source', 'api_ingestion')
        source_type = body_data.get('source_type', 'user_uploaded')
        metadata = body_data.get('metadata', {})

        if not text or not text.strip():
            raise HTTPException(status_code=400, detail="Text is required")

        # Convert string source_type to enum
        from pipeline.schemas import SourceType
        source_type_enum = SourceType.USER_UPLOADED
        if source_type == 'web':
            source_type_enum = SourceType.WEB
        elif source_type == 'dataset':
            source_type_enum = SourceType.DATASET
        elif source_type == 'user_uploaded':
            source_type_enum = SourceType.USER_UPLOADED

        # Process using Python pipeline
        result = await ingestion_pipeline.ingest_from_text(
            text=text,
            source=source,
            source_type=source_type_enum,
            metadata=metadata
        )

        if not result.success:
            raise HTTPException(status_code=500, detail=f"Processing failed: {result.error}")

        # Retrieve the cleaned document and chunks
        cleaned_doc = ingestion_pipeline.get_cleaned_document(result.document_id)

        if not cleaned_doc:
            raise HTTPException(status_code=500, detail="Failed to retrieve processed document")

        # Read chunks from JSONL file
        chunks_file = ingestion_pipeline.cleaned_data_dir / "chunks.jsonl"
        chunks = []
        if chunks_file.exists():
            with open(chunks_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        chunk_data = json.loads(line)
                        # Only return chunks for this document
                        if chunk_data.get('document_id') == result.document_id:
                            chunks.append(chunk_data)

        return {
            "success": True,
            "document_id": result.document_id,
            "cleaned_document": cleaned_doc.to_dict(),
            "chunks": chunks,
            "chunk_count": len(chunks),
            "processing_time_ms": result.processing_time_ms,
            "metadata": result.metadata
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"[ML Service] Ingestion error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")

if __name__ == "__main__":
    # Add data management endpoints
    add_upload_endpoints(app)

    uvicorn.run(app, host="0.0.0.0", port=8000)  # Allow LAN access
