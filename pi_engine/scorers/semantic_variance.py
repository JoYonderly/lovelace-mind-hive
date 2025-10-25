# pi_engine/scorers/semantic_variance.py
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
