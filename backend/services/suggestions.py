"""
services/suggestions.py — Generate personalized mental health suggestions.

Suggestions are tailored based on:
- Risk level (low / moderate / high)
- Dominant emotion detected
- Keywords found in answers
"""
from models.assessment import RiskLevel
from typing import List


# ─── Suggestion Bank ─────────────────────────────────────────────────────────

SUGGESTIONS_BY_RISK = {
    RiskLevel.LOW: [
        "🧘 Practice 10 minutes of mindfulness or meditation daily",
        "📓 Keep a gratitude journal — write 3 good things each day",
        "🚶 Take a 20-minute walk in nature to boost your mood",
        "😴 Maintain a consistent sleep schedule (7-9 hours)",
        "👥 Connect with a friend or family member this week",
        "📱 Try a relaxation app like Calm or Headspace",
        "🎨 Engage in a creative hobby — drawing, music, writing",
    ],
    RiskLevel.MODERATE: [
        "💬 Consider talking to a school counselor or trusted adult",
        "🧘 Practice deep breathing exercises when feeling overwhelmed",
        "📋 Break large tasks into small, manageable steps",
        "🏃 Exercise regularly — even 30 min/day significantly helps",
        "📵 Limit social media use to reduce comparison and anxiety",
        "📞 iCall India helpline: 9152987821 (free counseling)",
        "📖 Read about cognitive behavioral techniques for anxiety",
        "🌙 Establish a calming bedtime routine to improve sleep",
        "🥗 Eat balanced meals — nutrition directly affects mood",
    ],
    RiskLevel.HIGH: [
        "🆘 URGENT: Please speak to a mental health professional immediately",
        "📞 iCall (India): 9152987821 — free, confidential counseling",
        "📞 Vandrevala Foundation: 1860-2662-345 (24/7)",
        "📞 NIMHANS Helpline: 080-46110007",
        "🏥 Visit your nearest hospital's mental health department",
        "👨‍👩‍👧 Tell a trusted family member or friend how you're feeling",
        "🚫 Remove yourself from situations causing immediate distress",
        "📲 Crisis Text Line: Text HOME to 741741",
        "❤️ Remember: seeking help is a sign of strength, not weakness",
    ]
}

SUGGESTIONS_BY_EMOTION = {
    "sadness": [
        "🌅 Try to get sunlight exposure every morning",
        "🎵 Listen to uplifting music or create a mood-boosting playlist",
        "📝 Write down your feelings in a journal to process them",
    ],
    "anger": [
        "💨 Practice the 4-7-8 breathing technique when angry",
        "🥊 Try physical exercise like boxing or running to release tension",
        "⏸️ Use the STOP technique: Stop, Take a breath, Observe, Proceed",
    ],
    "fear": [
        "🧩 Challenge anxious thoughts with evidence-based thinking",
        "🔒 Focus on what you CAN control, not what you can't",
        "📚 Learn about exposure therapy techniques for anxiety",
    ],
    "joy": [
        "✨ Keep doing what's working for your mental wellness!",
        "🙏 Share your positive energy with others around you",
    ]
}


def get_suggestions(
    risk_level: RiskLevel,
    dominant_emotion: str,
    keywords: List[str]
) -> List[str]:
    """
    Generate personalized suggestions based on assessment results.
    
    Returns a list of 5-7 tailored suggestions.
    """
    suggestions = []
    
    # Base suggestions by risk level (always include)
    base = SUGGESTIONS_BY_RISK.get(risk_level, [])
    suggestions.extend(base[:5])  # Top 5 for risk level
    
    # Add emotion-specific suggestions
    emotion_tips = SUGGESTIONS_BY_EMOTION.get(dominant_emotion, [])
    suggestions.extend(emotion_tips[:2])
    
    # Add crisis resources for sleep issues if mentioned
    if any("sleep" in k or "insomnia" in k for k in keywords):
        suggestions.append("😴 Try sleep hygiene practices: no screens 1hr before bed, cool dark room")
    
    # Deduplicate while preserving order
    seen = set()
    unique_suggestions = []
    for s in suggestions:
        if s not in seen:
            seen.add(s)
            unique_suggestions.append(s)
    
    return unique_suggestions[:8]  # Max 8 suggestions
