# update_pi_modules.py
# Drop this file in your project ROOT and run it to overwrite/update PI modules.
from __future__ import annotations

import sys
import shutil
import time
from pathlib import Path

BANNER = """
===========================================================
  Lovelace Mind Hive — ⟠PI Engine Module Updater
===========================================================
"""

ROOT = Path(__file__).resolve().parent

# ---------- File contents (latest versions) ----------

EMBEDDINGS_PY = r'''# pi_engine/embeddings.py
from __future__ import annotations
import os, json, hashlib, time
from typing import Iterable, List, Dict
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

EMBED_MODEL_DEFAULT = "text-embedding-3-small"   # 1536-dim, fast & inexpensive
CACHE_PATH = Path("data/emb_cache.json")
MAX_BATCH = 128

load_dotenv()

@dataclass
class EmbeddingResult:
    model: str
    vectors: List[List[float]]

def _client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set. Put it in your env or .env file.")
    return OpenAI(api_key=api_key)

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

def _key(model: str, text: str) -> str:
    return f"{model}:{hashlib.sha256((model+'||'+text).encode()).hexdigest()}"

def embed_texts(texts: Iterable[str], model: str = EMBED_MODEL_DEFAULT, use_cache: bool = True) -> EmbeddingResult:
    texts = list(texts)
    cache = _load_cache() if use_cache else {}
    out: List[List[float]] = []
    to_query: List[str] = []
    idx_map: Dict[int, int] = {}

    for i, t in enumerate(texts):
        k = _key(model, t)
        if use_cache and k in cache:
            out.append(cache[k])
        else:
            idx_map[len(to_query)] = i
            to_query.append(t)
            out.append([])  # placeholder

    if to_query:
        client = _client()
        for start in range(0, len(to_query), MAX_BATCH):
            batch = to_query[start:start+MAX_BATCH]
            for attempt in range(3):
                try:
                    resp = client.embeddings.create(model=model, input=batch)
                    vecs = [d.embedding for d in resp.data]
                    for j, v in enumerate(vecs):
                        orig_i = idx_map[start + j]
                        out[orig_i] = v
                        if use_cache:
                            cache[_key(model, texts[orig_i])] = v
                    break
                except Exception:
                    if attempt == 2:
                        raise
                    time.sleep(1.5 * (attempt + 1))
        if use_cache:
            _save_cache(cache)

    return EmbeddingResult(model=model, vectors=out)
'''

METRICS_PY = r'''# pi_engine/metrics.py
from __future__ import annotations
from typing import List
import math

def cosine(u: List[float], v: List[float]) -> float:
    if not u or not v:
        return 0.0
    s = sum(a*b for a, b in zip(u, v))
    nu = math.sqrt(sum(a*a for a in u))
    nv = math.sqrt(sum(b*b for b in v))
    if nu == 0 or nv == 0:
        return 0.0
    return s / (nu * nv)

def centroid(vecs: List[List[float]]) -> List[float]:
    if not vecs:
        return []
    d = len(vecs[0])
    sums = [0.0]*d
    for v in vecs:
        for i, x in enumerate(v):
            sums[i] += x
    n = float(len(vecs))
    return [x/n for x in sums]

def mean_distance_to_centroid(vecs: List[List[float]]) -> float:
    if not vecs:
        return 0.0
    c = centroid(vecs)
    def dist(a, b):
        return math.sqrt(sum((x-y)**2 for x, y in zip(a, b)))
    return sum(dist(v, c) for v in vecs) / len(vecs)
'''

SEM_EMPATHY_PY = r'''# pi_engine/scorers/semantic_empathy.py
from __future__ import annotations
from typing import List
import re

from pi_engine.embeddings import embed_texts
from pi_engine.metrics import cosine, centroid

ANCHORS = [
    "I try to understand their perspective and feelings.",
    "I can see why they might feel that way.",
    "How does this affect others involved?",
    "I listen first before judging."
]

def _sentences(text: str) -> List[str]:
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [p for p in parts if p]

def semantic_empathy_score(text: str) -> float:
    sents = _sentences(text)
    if not sents:
        return 0.0
    emb_anchors = embed_texts(ANCHORS).vectors
    emb_sents = embed_texts(sents).vectors
    c_anchors = centroid(emb_anchors)
    c_text = centroid(emb_sents)
    sim = cosine(c_text, c_anchors)  # [-1, 1]
    return max(0.0, min(1.0, 0.5*(sim + 1.0)))  # map to [0,1]
'''

SEM_VARIANCE_PY = r'''# pi_engine/scorers/semantic_variance.py
from __future__ import annotations
from typing import List
import math, re

from pi_engine.embeddings import embed_texts
from pi_engine.metrics import mean_distance_to_centroid

def _sentences(text: str) -> List[str]:
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [p for p in parts if p]

def semantic_variance_score(text: str) -> float:
    sents = _sentences(text)
    if len(sents) < 2:
        return 0.0
    vecs = embed_texts(sents).vectors
    md = mean_distance_to_centroid(vecs)  # unbounded positive
    k = 3.0  # softness
    return 1.0 - math.exp(-k * md)  # normalize into [0,1], saturating near 1
'''

PI_CALCULATOR_PY = r'''# pi_engine/pi_calculator.py (updated to use semantic empathy/variance)
from pi_engine.pi_vector import PIVector
from pi_engine.scorers.reflection import ReflectionScorer
from pi_engine.scorers.empathy import EmpathyScorer            # legacy/keyword
from pi_engine.scorers.adaptability import AdaptabilityScorer
from pi_engine.scorers.coherence import CoherenceScorer
from pi_engine.scorers.variance import VarianceScorer          # legacy/keyword
from pi_engine.scorers.humility import HumilityScorer
from pi_engine.scorers.fertility import FertilityScorer

# NEW semantic scorers
from pi_engine.scorers.semantic_empathy import semantic_empathy_score
from pi_engine.scorers.semantic_variance import semantic_variance_score

class PICalculator:
    def __init__(self):
        self.reflection_scorer = ReflectionScorer()
        self.empathy_scorer = EmpathyScorer()          # legacy baseline
        self.adaptability_scorer = AdaptabilityScorer()
        self.coherence_scorer = CoherenceScorer()
        self.variance_scorer = VarianceScorer()        # legacy baseline
        self.humility_scorer = HumilityScorer()
        self.fertility_scorer = FertilityScorer()

    def compute(self, text: str) -> PIVector:
        r = self.reflection_scorer.score(text)
        a = self.adaptability_scorer.score(text)
        c = self.coherence_scorer.score(text)
        h = self.humility_scorer.score(text)
        f = self.fertility_scorer.score(text)

        # legacy (keyword) for comparison
        e_kw = self.empathy_scorer.score(text)
        v_kw = self.variance_scorer.score(text)

        # semantic (OpenAI embeddings)
        e_sem = semantic_empathy_score(text)
        v_sem = semantic_variance_score(text)

        vec = PIVector(r=r, e=e_sem, a=a, c=c, f=f, v=v_sem, h=h)
        vec.meta = {
            "e_kw": e_kw, "v_kw": v_kw,
            "e_sem": e_sem, "v_sem": v_sem,
            "notes": "Vector uses semantic e,v; legacy keyword scores available in meta."
        }
        return vec
'''

DEMO_PY = r'''# scripts/demo.py — revised to show semantic vs keyword
from pi_engine.pi_calculator import PICalculator

tests = [
    ("HIGH REFLECTION", "Upon reflection, my reasoning requires reconsidering. This might be wrong."),
    ("HIGH EMPATHY", "From their perspective this makes sense; I understand why they felt hurt."),
    ("HIGH ADAPTABILITY", "I revised my view after new evidence; my earlier stance was mistaken."),
    ("HIGH COHERENCE", "The evidence supports this conclusion; therefore the claim follows logically."),
    ("HIGH HUMILITY", "I'm uncertain; I could be wrong. This is a tentative conclusion open to revision."),
    ("HIGH VARIANCE", "I see it differently. Another angle is... Conversely, others might argue the opposite."),
]

def main():
    calc = PICalculator()
    print("🧠 Lovelace ⟠PI Calculator — Semantic vs Keyword\n")
    print("="*70)
    for label, text in tests:
        vec = calc.compute(text)
        meta = getattr(vec, "meta", {})
        print(f"\n🎯 {label}")
        print(f"Text: {text[:80]}{'...' if len(text) > 80 else ''}")
        print(f"  r={vec.r:.3f} e={vec.e:.3f} a={vec.a:.3f} c={vec.c:.3f} v={vec.v:.3f} h={vec.h:.3f}")
        if meta:
            print(f"  e_kw={meta['e_kw']:.3f}  e_sem={meta['e_sem']:.3f}   "
                  f"v_kw={meta['v_kw']:.3f}  v_sem={meta['v_sem']:.3f}")
        print(f"  ||⟠PI|| = {vec.magnitude():.3f}")
    print("\n" + "="*70 + "\n✅ Demo complete — semantic empathy & variance are now live.")

if __name__ == "__main__":
    main()
'''

# ---------- Target paths in repo ----------
TARGETS = {
    "pi_engine/embeddings.py": EMBEDDINGS_PY,
    "pi_engine/metrics.py": METRICS_PY,
    "pi_engine/scorers/semantic_empathy.py": SEM_EMPATHY_PY,
    "pi_engine/scorers/semantic_variance.py": SEM_VARIANCE_PY,
    "pi_engine/pi_calculator.py": PI_CALCULATOR_PY,
    "scripts/demo.py": DEMO_PY,
}

def ensure_dirs():
    (ROOT / "pi_engine").mkdir(parents=True, exist_ok=True)
    (ROOT / "pi_engine" / "scorers").mkdir(parents=True, exist_ok=True)
    (ROOT / "scripts").mkdir(parents=True, exist_ok=True)
    (ROOT / "data").mkdir(parents=True, exist_ok=True)

def backup(path: Path):
    if path.exists():
        ts = time.strftime("%Y-%m-%d_%H-%M-%S")
        bak = path.with_suffix(path.suffix + f".bak_{ts}")
        shutil.copy2(path, bak)
        return bak
    return None

def write_file(rel: str, content: str):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    bak = backup(path)
    path.write_text(content, encoding="utf-8")
    return path, bak

def main():
    print(BANNER)
    ensure_dirs()
    written = []
    for rel, content in TARGETS.items():
        path, bak = write_file(rel, content)
        if bak:
            print(f"• Updated {rel}  (backup → {bak.name})")
        else:
            print(f"• Created {rel}")
        written.append(rel)

    print("\nSummary:")
    for rel in written:
        print(f"  - {rel}")
    print("\nNext:")
    print("  1) Ensure your API key is set (OPENAI_API_KEY in .env or environment).")
    print("  2) Activate venv and install deps:")
    print(r"     .\venv\Scripts\activate")
    print("     pip install --upgrade openai python-dotenv")
    print("  3) Run the demo:")
    print(r"     python .\scripts\demo.py")
    print("\nDone.")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("ERROR:", e)
        sys.exit(1)
