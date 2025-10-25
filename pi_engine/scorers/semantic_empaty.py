# pi_engine/scorers/semantic_empathy.py
from __future__ import annotations
from typing import List
import re

from pi_engine.embeddings import embed_texts
from pi_engine.metrics import cosine, centroid

# A few concise empathy exemplars (seed set)
ANCHORS = [
    "I try to understand their perspective and feelings.",
    "I can see why they might feel that way.",
    "How does this affect others involved?",
    "I listen first before judging.",
]

def _sentences(text: str) -> List[str]:
    # simple splitter; swap for nltk if you prefer
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [p for p in parts if p]

def semantic_empathy_score(text: str) -> float:
    """
    0..1 score: cosine similarity between text centroid and empathy anchor centroid.
    """
    sents = _sentences(text)
    if not sents:
        return 0.0

    # embed anchors once + sentences
    emb_anchors = embed_texts(ANCHORS).vectors
    emb_sents = embed_texts(sents).vectors

    c_anchors = centroid(emb_anchors)
    c_text = centroid(emb_sents)

    sim = cosine(c_text, c_anchors)  # -1..1
    # map [-1,1] -> [0,1]
    return max(0.0, min(1.0, 0.5*(sim + 1.0)))
