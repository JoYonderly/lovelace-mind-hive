class CoherenceScorer:
    """
    Measures ethical coherence and logical consistency
    """

    LOGICAL_MARKERS = [
        'therefore', 'thus', 'hence', 'because', 'since',
        'follows that', 'implies', 'consequently', 'as a result',
        'it follows', 'leads to', 'means that'
    ]

    EVIDENCE_MARKERS = [
        'evidence', 'data', 'research', 'study', 'studies',
        'shows', 'demonstrates', 'indicates', 'suggests',
        'according to', 'based on', 'research shows'
    ]

    CONSISTENCY_MARKERS = [
        'consistent', 'coherent', 'aligned', 'compatible',
        'in line with', 'supports', 'reinforces', 'corroborates',
        'validates', 'confirms'
    ]

    CONTRADICTION_MARKERS = [
        'but', 'however', 'although', 'despite', 'yet',
        'on the other hand', 'conversely', 'nevertheless',
        'nonetheless', 'contradicts'
    ]

    def score(self, text):
        """
        Calculate coherence score [0, 1]

        Components:
        - Logical structure (30%)
        - Evidence-based reasoning (30%)
        - Internal consistency (40%)
        """
        text_lower = text.lower()

        # Logical connectors
        logical_count = sum(
            1 for marker in self.LOGICAL_MARKERS
            if marker in text_lower
        )
        logical_score = min(1.0, logical_count / 5)

        # Evidence markers
        evidence_count = sum(
            1 for marker in self.EVIDENCE_MARKERS
            if marker in text_lower
        )
        evidence_score = min(1.0, evidence_count / 5)

        # Consistency vs contradiction ratio
        consistency_count = sum(
            1 for marker in self.CONSISTENCY_MARKERS
            if marker in text_lower
        )
        contradiction_count = sum(
            1 for marker in self.CONTRADICTION_MARKERS
            if marker in text_lower
        )

        # Higher consistency relative to contradictions = higher score
        if consistency_count + contradiction_count > 0:
            consistency_ratio = consistency_count / (consistency_count + contradiction_count)
        else:
            consistency_ratio = 0.8  # Neutral-high default

        # Weighted combination
        coherence = (
                0.30 * logical_score +
                0.30 * evidence_score +
                0.40 * consistency_ratio
        )

        return coherence