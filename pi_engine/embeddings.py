# pi_engine/embeddings.py
from __future__ import annotations
import os, json, hashlib, time
from typing import Iterable, List, Dict, Optional
from dataclasses import dataclass
from pathlib import Path

# Optional imports (resolved lazily)
_openai_client = None
_st_model = None

EMBED_MODEL_OPENAI = os.getenv("EMBED_MODEL_OPENAI", "text-embedding-3-small")  # 1536-dim
LOCAL_MODEL_NAME   = os.getenv("LOCAL_EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")  # 384-dim
USE_LOCAL_ENV      = os.getenv("USE_LOCAL_EMBEDDINGS", "").strip() in {"1", "true", "True", "YES", "yes"}

CACHE_PATH = Path("data/emb_cache.json")
MAX_BATCH  = 128

@dataclass
class EmbeddingResult:
    model: str
    vectors: List[List[float]]
    provider: str  # "openai" or "local"

def _load_cache() -> Dict[str, List[float]]:
    if CACHE_PATH.exists():
        try:
            return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    return {}

def _save_cache(cache: Dict[str, List[float]]) -> None:
    CACHE_PATH.write_text(json.dumps(cache), encoding="utf-8")

def _key(model: str, text: str, provider: str) -> str:
    return f"{provider}:{model}:{hashlib.sha256((model+'||'+text).encode()).hexdigest()}"

# ---------------- OpenAI path ----------------
def _get_openai():
    global _openai_client
    if _openai_client is not None:
        return _openai_client
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set.")
    from openai import OpenAI  # import here to avoid hard dependency if unused
    _openai_client = OpenAI(api_key=api_key)
    return _openai_client

def _embed_openai(batch: List[str], model: str) -> List[List[float]]:
    client = _get_openai()
    resp = client.embeddings.create(model=model, input=batch)
    return [d.embedding for d in resp.data]

# ---------------- Local path ----------------
def _get_st_model():
    global _st_model
    if _st_model is not None:
        return _st_model
    from sentence_transformers import SentenceTransformer  # lazy import
    _st_model = SentenceTransformer(LOCAL_MODEL_NAME)      # CPU ok
    return _st_model

def _embed_local(batch: List[str]) -> List[List[float]]:
    model = _get_st_model()
    # returns numpy array; convert to plain python lists for json cache
    vecs = model.encode(batch, normalize_embeddings=True).tolist()
    return vecs

# ---------------- Public API ----------------
def embed_texts(
    texts: Iterable[str],
    model: Optional[str] = None,
    use_cache: bool = True
) -> EmbeddingResult:
    """
    Try OpenAI embeddings first (unless USE_LOCAL_EMBEDDINGS=1), fall back to local SentenceTransformer.
    Caches results in JSON (data/emb_cache.json). Order preserved.
    """
    provider_order = []
    if USE_LOCAL_ENV:
        provider_order = ["local", "openai"]  # user forced local first
    else:
        provider_order = ["openai", "local"]

    texts = list(texts)
    if not texts:
        return EmbeddingResult(model=model or EMBED_MODEL_OPENAI, vectors=[], provider=provider_order[0])

    cache = _load_cache() if use_cache else {}
    out: List[Optional[List[float]]] = [None] * len(texts)
    missing_idx = list(range(len(texts)))

    # Fill from cache first
    for i, t in enumerate(texts):
        # Try both providers’ cache keys (in case you switch providers later)
        hit = None
        for prov in ("openai", "local"):
            k = _key(model or EMBED_MODEL_OPENAI, t, prov)
            if k in cache:
                hit = cache[k]
                if out[i] is None:
                    out[i] = hit
                    if i in missing_idx:
                        missing_idx.remove(i)
                break

    last_error = None
    chosen_provider = None
    chosen_model = None

    # Work on remaining items
    if missing_idx:
        to_query = [texts[i] for i in missing_idx]
        for prov in provider_order:
            try:
                if prov == "openai":
                    chosen_model = model or EMBED_MODEL_OPENAI
                    # Batch in chunks
                    pos = 0
                    for start in range(0, len(to_query), MAX_BATCH):
                        batch = to_query[start:start+MAX_BATCH]
                        vecs = _embed_openai(batch, chosen_model)
                        for j, v in enumerate(vecs):
                            orig_i = missing_idx[pos + j]
                            out[orig_i] = v
                            if use_cache:
                                cache[_key(chosen_model, texts[orig_i], "openai")] = v
                        pos += len(batch)
                    chosen_provider = "openai"
                    break  # success
                else:
                    chosen_model = LOCAL_MODEL_NAME
                    pos = 0
                    for start in range(0, len(to_query), MAX_BATCH):
                        batch = to_query[start:start+MAX_BATCH]
                        vecs = _embed_local(batch)
                        for j, v in enumerate(vecs):
                            orig_i = missing_idx[pos + j]
                            out[orig_i] = v
                            if use_cache:
                                cache[_key(chosen_model, texts[orig_i], "local")] = v
                        pos += len(batch)
                    chosen_provider = "local"
                    break  # success
            except Exception as e:
                last_error = e
                # try next provider
                continue

        if use_cache:
            _save_cache(cache)

        # If still None anywhere, raise the last error
        if any(v is None for v in out):
            raise RuntimeError(f"Embedding failed (providers tried: {provider_order}). Last error: {last_error}")

    return EmbeddingResult(model=chosen_model or model or EMBED_MODEL_OPENAI,
                           vectors=[v for v in out], provider=chosen_provider or ("local" if USE_LOCAL_ENV else "openai"))
