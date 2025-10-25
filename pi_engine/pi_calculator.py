# pi_engine/pi_calculator.py (updated to use semantic empathy/variance)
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
