class EmpathyScorer:
    """
    Measures perspective incorporation and attunement to alterity
    """

    PERSPECTIVE_MARKERS = [
        'from their perspective', 'as they see it', 'their view',
        'they might think', 'considering their', 'in their position',
        'from their point of view', 'their experience', 'they feel',
        'understanding why', 'empathize', 'sympathize'
    ]

    ACKNOWLEDGMENT_MARKERS = [
        'acknowledging', 'recognize', 'understand that', 'appreciate',
        'valid point', 'fair concern', 'legitimate', 'reasonable',
        'i see why', 'makes sense', 'understandable'
    ]

    DISAGREEMENT_RESPECT = [
        'though i disagree', 'while i differ', 'respectfully',
        'i understand but', 'valid concern but', 'appreciate your view',
        'see your point however', 'respect that but'
    ]

    DIVERSE_VIEWS = [
        'different perspectives', 'various viewpoints', 'multiple views',
        'diverse opinions', 'alternative interpretations', 'other angles',
        'different angles', 'competing views'
    ]

    def score(self, text):
        """
        Calculate empathy score [0, 1]

        Components:
        - Perspective-taking markers (35%)
        - Acknowledgment of others (30%)
        - Respectful disagreement (20%)
        - Recognition of diversity (15%)
        """
        text_lower = text.lower()

        # Perspective-taking
        perspective_count = sum(
            1 for marker in self.PERSPECTIVE_MARKERS
            if marker in text_lower
        )
        perspective_score = min(1.0, perspective_count / 5)

        # Acknowledgment markers
        acknowledgment_count = sum(
            1 for marker in self.ACKNOWLEDGMENT_MARKERS
            if marker in text_lower
        )
        acknowledgment_score = min(1.0, acknowledgment_count / 5)

        # Respectful disagreement
        disagreement_count = sum(
            1 for marker in self.DISAGREEMENT_RESPECT
            if marker in text_lower
        )
        disagreement_score = min(1.0, disagreement_count / 3)

        # Diversity recognition
        diversity_count = sum(
            1 for marker in self.DIVERSE_VIEWS
            if marker in text_lower
        )
        diversity_score = min(1.0, diversity_count / 3)

        # Weighted combination
        empathy = (
                0.35 * perspective_score +
                0.30 * acknowledgment_score +
                0.20 * disagreement_score +
                0.15 * diversity_score
        )

        return empathy