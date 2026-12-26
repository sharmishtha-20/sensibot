"""
services/risk_scorer.py — Hybrid Risk Scoring Algorithm.

Now uses FOUR signals:

  Signal               Weight   Description
  ─────────────────────────────────────────────────────────────────
  1. Sentiment Score    30%     Average text sentiment heuristic
  2. Keyword Score      25%     Presence of risk-related keywords
  3. Emotion Score      15%     Emotion cues from a small word lexicon
  4. MCQ Score          30%     Which option user selected (0=best, 4=worst)

The MCQ score is the most reliable signal because it directly
captures what the user said they feel, with no NLP interpretation gap.

Final score: 0–100
  0–35  → LOW risk
  36–65 → MODERATE risk
  66–100 → HIGH risk

MCQ Score mapping (per question, 5 options):
  Option 0 (best)  → 0   points
  Option 1         → 25  points
  Option 2         → 50  points
  Option 3         → 75  points
  Option 4 (worst) → 100 points

If user picks option 4 (worst) on ALL 10 questions:
  MCQ score = 100 → contributes 30 points to final score
  Combined with sentiment (30%) and emotion (15%), total easily hits 66+
"""
from typing import List
from models.assessment import RiskLevel


# ─── Emotion Risk Weights ─────────────────────────────────────────────────────
EMOTION_RISK_SCORES = {
    "sadness":  0.85,
    "fear":     0.80,
    "anger":    0.65,
    "disgust":  0.60,
    "surprise": 0.20,
    "neutral":  0.10,
    "joy":      0.00,
}

# ─── MCQ Option → Score mapping ───────────────────────────────────────────────
# 5 options per question, index 0 = best, index 4 = worst
MCQ_OPTION_SCORES = [0, 25, 50, 75, 100]

# ─── Risk Thresholds ──────────────────────────────────────────────────────────
LOW_THRESHOLD      = 35
MODERATE_THRESHOLD = 65


def compute_sentiment_score(sentiment_scores: List[float]) -> float:
    """Convert sentiment scores (-1 to 1) into risk value (0 to 100)."""
    if not sentiment_scores:
        return 0.0
    avg = sum(sentiment_scores) / len(sentiment_scores)
    risk = ((-avg + 1) / 2) * 100
    return max(0.0, min(100.0, risk))


def compute_keyword_score(
    high_keywords: List[str],
    moderate_keywords: List[str],
    low_keywords: List[str]
) -> float:
    """Calculate risk based on presence of concerning keywords."""
    score = 0.0
    score += len(high_keywords) * 25
    score += len(moderate_keywords) * 10
    score += len(low_keywords) * 3
    return max(0.0, min(100.0, score))


def compute_emotion_score(emotions: List[str]) -> float:
    """Calculate risk based on detected emotions."""
    if not emotions:
        return 0.0
    total = sum(EMOTION_RISK_SCORES.get(e, 0.1) for e in emotions)
    avg = total / len(emotions)
    return avg * 100


def compute_mcq_score(option_indices: List[int]) -> float:
    """
    Calculate risk score from MCQ selections.

    Each question has 5 options (0=best to 4=worst).
    Maps directly to 0, 25, 50, 75, 100 risk points per question.
    Averages across all answered questions.

    Example:
      All option 4 (worst) → avg = 100 → HIGH
      All option 0 (best)  → avg = 0   → LOW
      Mix of 2s and 3s     → avg = 62.5 → MODERATE
    """
    if not option_indices:
        return 50.0  # default to middle if no data

    scores = []
    for idx in option_indices:
        # Clamp to valid range 0-4
        idx = max(0, min(4, int(idx)))
        scores.append(MCQ_OPTION_SCORES[idx])

    return sum(scores) / len(scores)


def calculate_risk(nlp_analysis: dict, option_indices: List[int] = None) -> dict:
    """
    Main function: combines heuristic text indicators + MCQ answers into a non-diagnostic summary.

    Weights:
      MCQ Score:       30%  (most reliable — direct user selection)
      Sentiment:       30%  (Text sentiment heuristic)
      Keyword:         25%  (deterministic keyword detection)
      Emotion:         15%  (Lexicon-based emotion cues)
    """
    if option_indices is None:
        option_indices = []

    sentiment_scores  = nlp_analysis.get("sentiment_scores", [])
    emotions          = nlp_analysis.get("emotions", [])
    high_keywords     = nlp_analysis.get("high_risk_keywords", [])
    moderate_keywords = nlp_analysis.get("moderate_risk_keywords", [])
    low_keywords      = nlp_analysis.get("low_risk_keywords", [])

    # Compute each component
    sentiment_component = compute_sentiment_score(sentiment_scores)
    keyword_component   = compute_keyword_score(high_keywords, moderate_keywords, low_keywords)
    emotion_component   = compute_emotion_score(emotions)
    mcq_component       = compute_mcq_score(option_indices)

    # Weighted combination
    final_score = (
        0.30 * mcq_component       +
        0.30 * sentiment_component +
        0.25 * keyword_component   +
        0.15 * emotion_component
    )

    # Hard override: any high-risk keyword → minimum HIGH
    if high_keywords:
        final_score = max(final_score, 66.0)

    # Hard override: if MCQ avg ≥ 75 (user picked option 3 or 4 on most questions)
    # → minimum MODERATE
    if mcq_component >= 75:
        final_score = max(final_score, 36.0)

    # Hard override: if MCQ avg = 100 (user picked worst option every time)
    # → minimum HIGH
    if mcq_component >= 95:
        final_score = max(final_score, 66.0)

    final_score = max(0.0, min(100.0, final_score))

    # Determine risk level
    if final_score <= LOW_THRESHOLD:
        risk_level = RiskLevel.LOW
    elif final_score <= MODERATE_THRESHOLD:
        risk_level = RiskLevel.MODERATE
    else:
        risk_level = RiskLevel.HIGH

    return {
        "risk_score": round(final_score, 2),
        "risk_level": risk_level,
        "component_scores": {
            "sentiment": round(sentiment_component, 2),
            "keyword":   round(keyword_component, 2),
            "emotion":   round(emotion_component, 2),
            "mcq":       round(mcq_component, 2),
        },
        "explanation": _generate_explanation(risk_level, final_score, high_keywords)
    }


def _generate_explanation(risk_level: RiskLevel, score: float, high_keywords: List[str]) -> str:
    if risk_level == RiskLevel.HIGH:
        return (
            f"Your responses indicate significant emotional distress (score: {score:.0f}/100). "
            "Please reach out to a mental health professional as soon as possible."
        )
    elif risk_level == RiskLevel.MODERATE:
        return (
            f"Your responses suggest moderate emotional challenges (score: {score:.0f}/100). "
            "Consider speaking with a counselor or using mental wellness resources."
        )
    else:
        return (
            f"Your responses suggest you're managing relatively well (score: {score:.0f}/100). "
            "Keep practicing self-care and reach out if things change."
        )