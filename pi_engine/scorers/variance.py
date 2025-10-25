class VarianceScorer:
    """
    Measures interpretive variance and productive difference
    """

    DIVERGENT_MARKERS = [
        'differently', 'alternative', 'another way', 'contrast',
        'unlike', 'distinct from', 'unique', 'uncommon',
        'unconventional', 'non-standard', 'atypical', 'unusual'
    ]

    UNIQUE_PERSPECTIVE = [
        'my take', 'my interpretation', 'i see it as', 'in my view',
        'from my angle', 'my understanding', 'the way i see it',
        'my perspective', 'personally', 'in my opinion'
    ]

    COMPLEXITY_MARKERS = [
        'nuanced', 'complex', 'multifaceted', 'layered',
        'intricate', 'sophisticated', 'complicated', 'subtle',
        'not simple', 'more to it', 'deeper than'
    ]

    def score(self, text):
        """
        Calculate variance score [0, 1]

        Components:
        - Divergent thinking markers (40%)
        - Unique perspective expression (30%)
        - Complexity acknowledgment (30%)

        Note: Full variance requires comparing to corpus centroid
        This is a simplified version for now
        """
        text_lower = text.lower()

        # Divergent markers
        divergent_count = sum(
            1 for marker in self.DIVERGENT_MARKERS
            if marker in text_lower
        )
        divergent_score = min(1.0, divergent_count / 5)

        # Unique perspective
        unique_count = sum(
            1 for marker in self.UNIQUE_PERSPECTIVE
            if marker in text_lower
        )
        unique_score = min(1.0, unique_count / 4)

        # Complexity markers
        complexity_count = sum(
            1 for marker in self.COMPLEXITY_MARKERS
            if marker in text_lower
        )
        complexity_score = min(1.0, complexity_count / 4)

        # Weighted combination
        variance = (
                0.40 * divergent_score +
                0.30 * unique_score +
                0.30 * complexity_score
        )

        return variance