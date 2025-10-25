class HumilityScorer:
    """
    Measures temporal humility via uncertainty quantification and provisional framing
    """

    UNCERTAINTY_MARKERS = [
        'uncertain', 'roughly', 'approximately', 'might', 'possibly',
        'perhaps', 'could be', 'seems like', 'appears to', 'likely',
        'probably', 'maybe', 'unclear', 'tentative', 'provisional'
    ]

    PROVISIONAL_MARKERS = [
        'as of now', 'given current evidence', 'subject to revision',
        'pending further data', 'preliminary', 'initial assessment',
        'may change', 'not final', 'open to correction', 'so far',
        'at this point', 'current understanding', 'for now'
    ]

    CONFIDENCE_MARKERS = [
        'confidence:', 'credence:', 'probability:', 'p(',
        'likelihood:', 'certainty:', '%'
    ]

    def score(self, text):
        """
        Calculate humility score [0, 1]

        Components:
        - Uncertainty markers (40%)
        - Provisional framing (40%)
        - Explicit confidence/probability statements (20%)
        """
        text_lower = text.lower()

        # Count uncertainty markers
        uncertainty_count = sum(
            1 for marker in self.UNCERTAINTY_MARKERS
            if marker in text_lower
        )
        uncertainty_score = min(1.0, uncertainty_count / 10)

        # Count provisional framing markers
        provisional_count = sum(
            1 for marker in self.PROVISIONAL_MARKERS
            if marker in text_lower
        )
        provisional_score = min(1.0, provisional_count / 5)

        # Check for explicit confidence statements
        confidence_count = sum(
            1 for marker in self.CONFIDENCE_MARKERS
            if marker in text_lower
        )
        confidence_score = min(1.0, confidence_count / 3)

        # Weighted combination
        humility = (
                0.40 * uncertainty_score +
                0.40 * provisional_score +
                0.20 * confidence_score
        )

        return humility