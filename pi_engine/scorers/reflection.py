class ReflectionScorer:
    def score(self, text):
        text_lower = text.lower()
        markers = ['reflection', 'reconsidering', 'uncertain', 'might', 'perhaps']
        count = sum(1 for m in markers if m in text_lower)
        return min(1.0, count / 5)
