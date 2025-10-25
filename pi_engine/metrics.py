# pi_engine/metrics.py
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
