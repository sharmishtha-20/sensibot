"""
services/nlp_service.py — HuggingFace NLP sentiment and emotion analysis.

Two models are used:
1. cardiffnlp/twitter-roberta-base-sentiment — sentiment (pos/neg/neutral)
2. bhadresh-savani/distilbert-base-uncased-emotion — emotion classification

Models download automatically on first run (~500MB). After that they're cached.
"""
from transformers import pipeline
from typing import List, Tuple
import re

# ─── Mental Health Keyword Lists ─────────────────────────────────────────────
# These keywords increase the risk score when found in user answers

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

# ─── Model Loading ────────────────────────────────────────────────────────────

_sentiment_model = None
_emotion_model = None


def load_models():
    """
    Lazy-load HuggingFace models (only when first needed).
    This avoids slow startup time — models load on first API call.
    """
    global _sentiment_model, _emotion_model
    
    if _sentiment_model is None:
        print("📥 Loading sentiment model...")
        _sentiment_model = pipeline(
            "sentiment-analysis",
            model="cardiffnlp/twitter-roberta-base-sentiment-latest",
            tokenizer="cardiffnlp/twitter-roberta-base-sentiment-latest",
            max_length=512,
            truncation=True
        )
    
    if _emotion_model is None:
        print("📥 Loading emotion model...")
        _emotion_model = pipeline(
            "text-classification",
            model="bhadresh-savani/distilbert-base-uncased-emotion",
            top_k=1
        )


# ─── Analysis Functions ───────────────────────────────────────────────────────

def analyze_sentiment(text: str) -> Tuple[str, float]:
    """
    Analyze sentiment of text.
    
    Returns:
        (sentiment_label, score)
        sentiment_label: "positive", "negative", or "neutral"
        score: -1.0 (very negative) to 1.0 (very positive)
    """
    load_models()
    
    result = _sentiment_model(text)[0]
    label = result["label"].lower()
    confidence = result["score"]
    
    # Normalize label names from model output
    if "positive" in label or label == "label_2":
        return "positive", confidence
    elif "negative" in label or label == "label_0":
        return "negative", -confidence  # Negative score for negative sentiment
    else:
        return "neutral", 0.0


def analyze_emotion(text: str) -> Tuple[str, float]:
    """
    Classify the primary emotion in text.
    
    Returns:
        (emotion_label, confidence)
        emotion_label: joy, sadness, anger, fear, disgust, surprise, neutral
    """
    load_models()
    
    result = _emotion_model(text)[0]
    if isinstance(result, list):
        result = result[0]
    
    return result["label"], result["score"]


def extract_keywords(text: str) -> dict:
    """
    Scan text for mental health related keywords.
    
    Returns dict with risk_level and list of found keywords.
    """
    text_lower = text.lower()
    found = {"high": [], "moderate": [], "low": []}
    
    for keyword in HIGH_RISK_KEYWORDS:
        if keyword in text_lower:
            found["high"].append(keyword)
    
    for keyword in MODERATE_RISK_KEYWORDS:
        if keyword in text_lower:
            found["moderate"].append(keyword)
    
    for keyword in LOW_RISK_KEYWORDS:
        if keyword in text_lower:
            found["low"].append(keyword)
    
    return found


def analyze_text(text: str) -> dict:
    """
    Full NLP analysis pipeline for a single piece of text.
    
    Returns combined sentiment, emotion, and keyword analysis.
    """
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
        "keyword_risk_breakdown": keywords
    }


def analyze_all_answers(answers: List[str]) -> dict:
    """
    Run NLP analysis on all user answers from the questionnaire.
    
    Returns aggregated analysis across all answers.
    """
    sentiment_scores = []
    emotions = []
    all_keywords = {"high": [], "moderate": [], "low": []}
    per_answer_analysis = []
    
    for answer in answers:
        if not answer.strip():
            continue
        
        result = analyze_text(answer)
        sentiment_scores.append(result["sentiment_score"])
        emotions.append(result["emotion"])
        
        breakdown = result["keyword_risk_breakdown"]
        all_keywords["high"].extend(breakdown["high"])
        all_keywords["moderate"].extend(breakdown["moderate"])
        all_keywords["low"].extend(breakdown["low"])
        
        per_answer_analysis.append(result)
    
    # Aggregate sentiment
    avg_sentiment = sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0
    
    # Most frequent emotion
    emotion_counts = {}
    for e in emotions:
        emotion_counts[e] = emotion_counts.get(e, 0) + 1
    dominant_emotion = max(emotion_counts, key=emotion_counts.get) if emotion_counts else "neutral"
    
    return {
        "sentiment_scores": sentiment_scores,
        "average_sentiment": avg_sentiment,
        "emotions": emotions,
        "emotion_distribution": emotion_counts,
        "dominant_emotion": dominant_emotion,
        "high_risk_keywords": list(set(all_keywords["high"])),
        "moderate_risk_keywords": list(set(all_keywords["moderate"])),
        "low_risk_keywords": list(set(all_keywords["low"])),
        "per_answer_analysis": per_answer_analysis
    }
