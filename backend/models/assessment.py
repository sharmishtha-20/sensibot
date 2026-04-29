"""
models/assessment.py — Models for chat sessions and assessment results.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class RiskLevel(str, Enum):
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"


class EmotionLabel(str, Enum):
    JOY = "joy"
    SADNESS = "sadness"
    ANGER = "anger"
    FEAR = "fear"
    DISGUST = "disgust"
    SURPRISE = "surprise"
    NEUTRAL = "neutral"


# ─── Chat Message ─────────────────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    message: str
    question_index: int = 0
    option_index: Optional[int] = None   # ← NEW: 0=best, 4=worst


class ChatResponse(BaseModel):
    session_id: str
    bot_message: str
    question_index: int
    is_complete: bool = False
    options: list = []


# ─── NLP Analysis Result ──────────────────────────────────────────────────────

class SentimentResult(BaseModel):
    sentiment: str
    sentiment_score: float
    emotion: EmotionLabel
    emotion_confidence: float
    keywords_found: List[str]


# ─── Final Assessment ─────────────────────────────────────────────────────────

class AssessmentResult(BaseModel):
    user_id: str
    session_id: str
    answers: List[str]
    sentiment_scores: List[float]
    emotions_detected: List[str]
    keywords_found: List[str]
    risk_score: float
    risk_level: RiskLevel
    suggestions: List[str]
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AssessmentResponse(BaseModel):
    assessment_id: str
    risk_level: RiskLevel
    risk_score: float
    risk_description: str
    emotions_summary: dict
    suggestions: List[str]
    created_at: datetime