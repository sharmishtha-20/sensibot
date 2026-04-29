"""
routers/assessment.py — Assessment analysis and results endpoints.
"""
from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from bson import ObjectId

from middleware.auth_middleware import get_current_user
from database import get_sessions_collection, get_assessments_collection
from services.nlp_service import analyze_all_answers
from services.risk_scorer import calculate_risk
from services.suggestions import get_suggestions

router = APIRouter()


@router.post("/analyze/{session_id}")
async def analyze_session(session_id: str, current_user=Depends(get_current_user)):
    """
    Run full analysis on a completed chat session.
    Now uses option_indices (MCQ selections) as a core scoring signal.
    """
    sessions = get_sessions_collection()
    assessments = get_assessments_collection()
    user_id = str(current_user["_id"])

    # Fetch session
    session = await sessions.find_one({"session_id": session_id, "user_id": user_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if not session.get("is_complete"):
        raise HTTPException(status_code=400, detail="Session is not yet complete")

    # Return cached result if already analyzed
    existing = await assessments.find_one({"session_id": session_id})
    if existing:
        existing["_id"] = str(existing["_id"])
        return _format_response(existing)

    answers = session.get("answers", [])
    if not answers:
        raise HTTPException(status_code=400, detail="No answers found in session")

    # ── Get MCQ option indices ──────────────────────────────────────────────
    # These are the 0-4 index of which option the user selected per question
    option_indices = session.get("option_indices", [])

    # ── Run NLP Analysis ────────────────────────────────────────────────────
    nlp_results = analyze_all_answers(answers)

    # ── Compute Risk Score (now includes MCQ component) ─────────────────────
    risk_data = calculate_risk(nlp_results, option_indices=option_indices)

    # ── Generate Suggestions ────────────────────────────────────────────────
    all_keywords = (
        nlp_results["high_risk_keywords"] +
        nlp_results["moderate_risk_keywords"] +
        nlp_results["low_risk_keywords"]
    )
    suggestions = get_suggestions(
        risk_level=risk_data["risk_level"],
        dominant_emotion=nlp_results["dominant_emotion"],
        keywords=all_keywords
    )

    # ── Store Assessment ─────────────────────────────────────────────────────
    assessment_doc = {
        "user_id": user_id,
        "session_id": session_id,
        "answers": answers,
        "option_indices": option_indices,
        "sentiment_scores": nlp_results["sentiment_scores"],
        "emotions_detected": nlp_results["emotions"],
        "emotion_distribution": nlp_results["emotion_distribution"],
        "dominant_emotion": nlp_results["dominant_emotion"],
        "keywords_found": all_keywords,
        "high_risk_keywords": nlp_results["high_risk_keywords"],
        "risk_score": risk_data["risk_score"],
        "risk_level": risk_data["risk_level"].value,
        "component_scores": risk_data["component_scores"],
        "explanation": risk_data["explanation"],
        "suggestions": suggestions,
        "created_at": datetime.utcnow()
    }

    result = await assessments.insert_one(assessment_doc)
    assessment_doc["_id"] = str(result.inserted_id)

    return _format_response(assessment_doc)


@router.get("/result/{assessment_id}")
async def get_result(assessment_id: str, current_user=Depends(get_current_user)):
    assessments = get_assessments_collection()
    doc = await assessments.find_one({
        "_id": ObjectId(assessment_id),
        "user_id": str(current_user["_id"])
    })
    if not doc:
        raise HTTPException(status_code=404, detail="Assessment not found")
    doc["_id"] = str(doc["_id"])
    return _format_response(doc)


@router.get("/history")
async def get_history(current_user=Depends(get_current_user)):
    assessments = get_assessments_collection()
    cursor = assessments.find(
        {"user_id": str(current_user["_id"])},
        sort=[("created_at", -1)]
    )
    results = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        results.append({
            "id": doc["_id"],
            "risk_level": doc["risk_level"],
            "risk_score": doc["risk_score"],
            "created_at": doc["created_at"]
        })
    return {"assessments": results, "total": len(results)}


def _format_response(doc: dict) -> dict:
    return {
        "assessment_id": doc["_id"],
        "risk_level": doc["risk_level"],
        "risk_score": doc["risk_score"],
        "risk_description": doc.get("explanation", ""),
        "dominant_emotion": doc.get("dominant_emotion", "neutral"),
        "emotion_distribution": doc.get("emotion_distribution", {}),
        "component_scores": doc.get("component_scores", {}),
        "suggestions": doc.get("suggestions", []),
        "keywords_found": doc.get("keywords_found", []),
        "created_at": doc.get("created_at")
    }