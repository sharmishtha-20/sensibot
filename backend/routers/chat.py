"""
routers/chat.py — Chatbot conversation endpoints.
"""
from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
import uuid

from models.assessment import ChatRequest, ChatResponse
from middleware.auth_middleware import get_current_user
from database import get_sessions_collection

router = APIRouter()

QUESTIONS = [
    {
        "index": 0,
        "text": "Hi! I'm Sensibot 🌱 Welcome! Let's start with a simple question.\n\nHow have you been feeling overall in the past two weeks?",
        "dimension": "general_wellbeing",
        "options": [
            "😊 Very good — feeling happy and positive",
            "🙂 Good — mostly fine with minor ups and downs",
            "😐 Neutral — neither good nor bad",
            "😔 Not great — feeling low quite often",
            "😢 Very bad — struggling a lot"
        ]
    },
    {
        "index": 1,
        "text": "How would you rate your mood over the past two weeks?",
        "dimension": "mood",
        "options": [
            "😄 Excellent — I feel great most of the time",
            "🙂 Good — mostly positive",
            "😐 Average — mixed feelings",
            "😟 Poor — more sad than happy",
            "😞 Very poor — feeling down almost every day"
        ]
    },
    {
        "index": 2,
        "text": "How has your sleep been recently?",
        "dimension": "sleep",
        "options": [
            "😴 Very good — sleeping 7-9 hours, feel rested",
            "🙂 Okay — mostly fine, occasional bad nights",
            "😐 Irregular — some nights good, some bad",
            "😟 Poor — trouble falling or staying asleep",
            "😩 Very poor — barely sleeping or sleeping too much"
        ]
    },
    {
        "index": 3,
        "text": "Have you been experiencing feelings of hopelessness or emptiness?",
        "dimension": "depression_screening",
        "options": [
            "❌ Not at all — I feel hopeful about the future",
            "🔸 Rarely — only occasionally",
            "🔶 Sometimes — a few times a week",
            "🔴 Often — most days",
            "⛔ Almost always — I feel this way nearly every day"
        ]
    },
    {
        "index": 4,
        "text": "How has your energy and motivation been lately?",
        "dimension": "anhedonia",
        "options": [
            "⚡ Very high — I feel motivated and energetic",
            "🙂 Good — mostly motivated",
            "😐 Average — some days better than others",
            "😔 Low — I find it hard to get started on things",
            "😩 Very low — I have no energy or motivation at all"
        ]
    },
    {
        "index": 5,
        "text": "How often have you been feeling anxious or excessively worried?",
        "dimension": "anxiety",
        "options": [
            "😌 Never — I feel calm and relaxed",
            "🔸 Rarely — only in stressful situations",
            "🔶 Sometimes — a few times a week",
            "😰 Often — anxious most of the time",
            "😱 Always — constant anxiety affecting daily life"
        ]
    },
    {
        "index": 6,
        "text": "How are your relationships with friends and family?",
        "dimension": "social_support",
        "options": [
            "❤️ Very connected — strong support system",
            "🙂 Good — feel supported most of the time",
            "😐 Okay — some connections but could be better",
            "😔 Isolated — feeling distant from others",
            "💔 Very isolated — feel completely alone"
        ]
    },
    {
        "index": 7,
        "text": "Have you had any thoughts of harming yourself or feeling like things would be better without you?",
        "dimension": "safety_screening",
        "options": [
            "❌ No — never had such thoughts",
            "🔸 Rarely — fleeting thoughts but not serious",
            "🔶 Sometimes — occasional thoughts",
            "🔴 Often — these thoughts come frequently",
            "⛔ Yes — I am having these thoughts right now"
        ]
    },
    {
        "index": 8,
        "text": "How are you coping with stress and challenges in your life?",
        "dimension": "coping",
        "options": [
            "💪 Very well — healthy coping strategies",
            "🙂 Well — managing mostly fine",
            "😐 Okay — struggling sometimes but managing",
            "😔 Poorly — unhealthy coping (e.g. avoiding, overeating)",
            "😩 Very poorly — not coping at all"
        ]
    },
    {
        "index": 9,
        "text": "How would you describe your overall mental health right now?",
        "dimension": "open_ended",
        "options": [
            "🌟 Excellent — I am doing really well",
            "😊 Good — mostly positive with minor concerns",
            "😐 Fair — some struggles but managing",
            "😔 Poor — significant difficulties",
            "💔 Very poor — I am really struggling"
        ]
    },
]

TOTAL_QUESTIONS = len(QUESTIONS)


@router.post("/message", response_model=ChatResponse)
async def send_message(data: ChatRequest, current_user=Depends(get_current_user)):
    sessions = get_sessions_collection()
    user_id = str(current_user["_id"])

    # ── Create or retrieve session ──────────────────────────────────────────
    if not data.session_id:
        session_id = str(uuid.uuid4())
        session_doc = {
            "session_id": session_id,
            "user_id": user_id,
            "answers": [],
            "option_indices": [],
            "current_question": 0,
            "created_at": datetime.utcnow(),
            "is_complete": False
        }
        await sessions.insert_one(session_doc)
    else:
        session_id = data.session_id
        session_doc = await sessions.find_one({"session_id": session_id, "user_id": user_id})
        if not session_doc:
            raise HTTPException(status_code=404, detail="Session not found")

    # ── Store the user's answer AND detect which option index was chosen ────
    if data.message.strip():
        # Detect option index by matching answer text to options list
        option_index = data.option_index
        current_q_idx = session_doc.get("current_question", 0)

        if option_index is None and current_q_idx < TOTAL_QUESTIONS:
            q_options = QUESTIONS[current_q_idx].get("options", [])
            for i, opt in enumerate(q_options):
                if data.message.strip() == opt.strip():
                    option_index = i
                    break

        # Default to middle option if detection fails
        if option_index is None:
            option_index = 2

        await sessions.update_one(
            {"session_id": session_id},
            {
                "$push": {
                    "answers": data.message,
                    "option_indices": option_index
                }
            }
        )

    current_q = session_doc.get("current_question", 0)
    next_q_index = current_q + 1

    await sessions.update_one(
        {"session_id": session_id},
        {"$set": {"current_question": next_q_index}}
    )

    # ── Check if questionnaire is complete ─────────────────────────────────
    if next_q_index >= TOTAL_QUESTIONS:
        await sessions.update_one(
            {"session_id": session_id},
            {"$set": {"is_complete": True, "completed_at": datetime.utcnow()}}
        )
        return ChatResponse(
            session_id=session_id,
            bot_message=(
                "Thank you for sharing so openly with me 💙 "
                "I really appreciate your trust. I'm now analyzing your responses to provide "
                "you with personalized insights. Please click 'View My Results' below."
            ),
            question_index=next_q_index,
            is_complete=True,
            options=[]
        )

    # ── Return next question ────────────────────────────────────────────────
    next_question = QUESTIONS[next_q_index]
    return ChatResponse(
        session_id=session_id,
        bot_message=next_question["text"],
        question_index=next_q_index,
        is_complete=False,
        options=next_question.get("options", [])
    )


@router.get("/start")
async def start_chat(current_user=Depends(get_current_user)):
    first = QUESTIONS[0]
    return {
        "message": first["text"],
        "options": first.get("options", []),
        "question_index": 0,
        "total_questions": TOTAL_QUESTIONS
    }


@router.get("/session/{session_id}")
async def get_session(session_id: str, current_user=Depends(get_current_user)):
    sessions = get_sessions_collection()
    session = await sessions.find_one({
        "session_id": session_id,
        "user_id": str(current_user["_id"])
    })
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    session["_id"] = str(session["_id"])
    return session