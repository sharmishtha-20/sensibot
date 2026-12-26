"""
services/nlp_service.py — Lightweight, transparent text analysis.

This implementation uses a small word/phrase lexicon instead of loading
large Transformer models. It is designed for low-memory hosting. Its
sentiment and emotion signals are heuristic indicators, not clinical
measurements or a diagnosis.
"""
from typing import List, Tuple
import re

HIGH_RISK_KEYWORDS = [
    "suicide", "kill myself", "end my life", "want to die", "better off dead",
    "no reason to live", "self harm", "hurt myself", "cutting", "overdose",
    "hopeless", "worthless", "can't go on", "give up on life"
]

MODERATE_RISK_KEYWORDS = [
    "depressed", "depression", "anxious", "anxiety", "panic attack",
    "can't sleep", "insomnia", "eating disorder", "trauma", "abuse",
    "crying all the time", "no motivation", "empty", "numb", "isolated",
    "no friends", "loneliness", "overwhelmed", "exhausted", "burnout"
]

LOW_RISK_KEYWORDS = [
    "stressed", "worried", "sad", "tired", "frustrated", "nervous",
    "unhappy", "down", "upset", "trouble sleeping", "distracted"
]

POSITIVE_WORDS = {
    "happy", "good", "great", "calm", "hopeful", "confident", "supported",
    "motivated", "peaceful", "grateful", "joy", "love", "excited", "safe",
    "relaxed", "energetic", "positive", "better", "well"
}
NEGATIVE_WORDS = {
    "sad", "bad", "angry", "afraid", "scared", "anxious", "depressed",
    "hopeless", "worthless", "lonely", "empty", "numb", "tired", "hurt",
    "upset", "worried", "stress", "stressed", "overwhelmed", "exhausted",
    "frustrated", "panic", "crying", "isolated", "unhappy"
}
EMOTION_WORDS = {
    "joy": {"happy", "joy", "glad", "excited", "grateful", "delighted", "love"},
    "sadness": {"sad", "crying", "hopeless", "lonely", "empty", "unhappy", "worthless"},
    "anger": {"angry", "mad", "furious", "irritated", "frustrated"},
    "fear": {"afraid", "scared", "fear", "anxious", "anxiety", "panic", "worried"},
    "disgust": {"disgusted", "hate", "awful"},
    "surprise": {"surprised", "shocked", "amazed"},
}


def _words(text: str) -> List[str]:
    return re.findall(r"[a-z']+", (text or "").lower())


def _has_phrase(text_lower: str, phrase: str) -> bool:
    match = re.search(
        r"(?<![a-z])" + re.escape(phrase.lower()) + r"(?![a-z])",
        text_lower
    )
    if not match:
        return False

    # Avoid treating clearly negated statements as positive keyword matches.
    prefix = text_lower[max(0, match.start() - 32):match.start()]
    if re.search(r"(?:\\bnot\\s+|\\bnever\\s+|\\bno\\s+|\\bwithout\\s+|\\bdon't\\s+|\\bdo not\\s+|\\bdoesn't\\s+)$", prefix):
        return False
    return True


def load_models():
    """Compatibility no-op; this lightweight implementation loads no models."""
    return None


def analyze_sentiment(text: str) -> Tuple[str, float]:
    words = _words(text)
    if not words:
        return "neutral", 0.0

    positive = sum(word in POSITIVE_WORDS for word in words)
    negative = sum(word in NEGATIVE_WORDS for word in words)

    # Basic negation handling for common constructions such as "not happy".
    for index, word in enumerate(words):
        if index and words[index - 1] in {"not", "never", "no"}:
            if word in POSITIVE_WORDS:
                positive -= 1
                negative += 1
            elif word in NEGATIVE_WORDS:
                negative -= 1
                positive += 1

    if positive == negative:
        return "neutral", 0.0

    score = (positive - negative) / max(3, len(words) * 0.25)
    score = max(-1.0, min(1.0, score))
    return ("positive", score) if score > 0 else ("negative", score)


def analyze_emotion(text: str) -> Tuple[str, float]:
    words = set(_words(text))
    counts = {label: len(words & vocabulary) for label, vocabulary in EMOTION_WORDS.items()}
    if not any(counts.values()):
        return "neutral", 0.0
    label = max(counts, key=counts.get)
    confidence = counts[label] / sum(counts.values())
    return label, round(confidence, 4)


def extract_keywords(text: str) -> dict:
    text_lower = (text or "").lower()
    return {
        "high": [word for word in HIGH_RISK_KEYWORDS if _has_phrase(text_lower, word)],
        "moderate": [word for word in MODERATE_RISK_KEYWORDS if _has_phrase(text_lower, word)],
        "low": [word for word in LOW_RISK_KEYWORDS if _has_phrase(text_lower, word)],
    }


def analyze_text(text: str) -> dict:
    sentiment_label, sentiment_score = analyze_sentiment(text)
    emotion_label, emotion_confidence = analyze_emotion(text)
    keywords = extract_keywords(text)
    all_keywords = keywords["high"] + keywords["moderate"] + keywords["low"]
    return {
        "sentiment": sentiment_label,
        "sentiment_score": sentiment_score,
        "emotion": emotion_label,
        "emotion_confidence": emotion_confidence,
        "keywords_found": all_keywords,
        "keyword_risk_breakdown": keywords,
    }


def analyze_all_answers(answers: List[str]) -> dict:
    sentiment_scores = []
    emotions = []
    all_keywords = {"high": [], "moderate": [], "low": []}
    per_answer_analysis = []

    for answer in answers:
        if not isinstance(answer, str) or not answer.strip():
            continue
        result = analyze_text(answer)
        sentiment_scores.append(result["sentiment_score"])
        emotions.append(result["emotion"])
        for level in all_keywords:
            all_keywords[level].extend(result["keyword_risk_breakdown"][level])
        per_answer_analysis.append(result)

    average_sentiment = (
        sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0.0
    )
    emotion_distribution = {}
    for emotion in emotions:
        emotion_distribution[emotion] = emotion_distribution.get(emotion, 0) + 1
    dominant_emotion = (
        max(emotion_distribution, key=emotion_distribution.get)
        if emotion_distribution else "neutral"
    )

    return {
        "sentiment_scores": sentiment_scores,
        "average_sentiment": average_sentiment,
        "emotions": emotions,
        "emotion_distribution": emotion_distribution,
        "dominant_emotion": dominant_emotion,
        "high_risk_keywords": sorted(set(all_keywords["high"])),
        "moderate_risk_keywords": sorted(set(all_keywords["moderate"])),
        "low_risk_keywords": sorted(set(all_keywords["low"])),
        "per_answer_analysis": per_answer_analysis,
    }
