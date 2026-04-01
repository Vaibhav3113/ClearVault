def calculate_confidence(answer: str, sources: list) -> dict:
    if len(sources) == 0:
        score = 0.2
    elif len(sources) == 1:
        score = 0.65
    else:
        score = 0.85

    if any(phrase in answer.lower() for phrase in
           ["i don't know", "no information", "not mentioned", "unclear"]):
        score -= 0.3

    score = max(0.0, min(1.0, score))

    if score >= 0.80:
        label = "HIGH"
    elif score >= 0.50:
        label = "MEDIUM"
    else:
        label = "LOW"

    return {
        "confidence": round(score, 2),
        "confidence_label": label,
        "flagged": score < 0.50
    }