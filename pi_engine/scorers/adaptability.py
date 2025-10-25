class AdaptabilityScorer:
    """
    Measures plasticity under distribution shift and capacity for revision
    """

    REVISION_MARKERS = [
        'revised my view', 'changed my mind', 'reconsidering',
        'rethinking', 'updated my understanding', 'correction',
        'i was wrong', 'mistaken', 'previously thought', 'now i think',
        'shifting my position', 'adjusting my view'
    ]

    LEARNING_MARKERS = [
        'learned', 'discovered', 'realized', 'came to understand',
        'new information', 'fresh perspective', 'eye-opening',
        'insight', 'revelation', 'enlightening', 'illuminating'
    ]

    OPENNESS_MARKERS = [
        'open to', 'willing to reconsider', 'could be wrong',
        'might need to revise', 'open-minded', 'flexible',
        'adaptable', 'receptive', 'open to change', 'willing to update'
    ]

    NOVELTY_MARKERS = [
        'new approach', 'different angle', 'novel perspective',
        'fresh take', 'innovative', 'unconventional', 'alternative',
        'creative solution', 'thinking differently', 'new way'
    ]

    def score(self, text):
        """
        Calculate adaptability score [0, 1]

        Components:
        - Self-revision markers (35%)
        - Learning indicators (25%)
        - Openness to change (25%)
        - Novelty/exploration (15%)
        """
        text_lower = text.lower()

        # Revision markers
        revision_count = sum(
            1 for marker in self.REVISION_MARKERS
            if marker in text_lower
        )
        revision_score = min(1.0, revision_count / 3)

        # Learning indicators
        learning_count = sum(
            1 for marker in self.LEARNING_MARKERS
            if marker in text_lower
        )
        learning_score = min(1.0, learning_count / 5)

        # Openness markers
        openness_count = sum(
            1 for marker in self.OPENNESS_MARKERS
            if marker in text_lower
        )
        openness_score = min(1.0, openness_count / 4)

        # Novelty markers
        novelty_count = sum(
            1 for marker in self.NOVELTY_MARKERS
            if marker in text_lower
        )
        novelty_score = min(1.0, novelty_count / 4)

        # Weighted combination
        adaptability = (
                0.35 * revision_score +
                0.25 * learning_score +
                0.25 * openness_score +
                0.15 * novelty_score
        )

        return adaptability