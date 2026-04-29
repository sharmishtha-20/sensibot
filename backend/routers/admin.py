"""
routers/admin.py — Admin analytics endpoints.
All routes require admin role (enforced by get_admin_user dependency).

GET /admin/stats           — Overview stats
GET /admin/users           — List all users
GET /admin/assessments     — All assessments with filters
"""
from fastapi import APIRouter, Depends
from datetime import datetime, timedelta

from middleware.auth_middleware import get_admin_user
from database import get_users_collection, get_assessments_collection, get_sessions_collection

router = APIRouter()


@router.get("/stats")
async def get_stats(admin=Depends(get_admin_user)):
    """
    Dashboard overview statistics.
    Returns counts, risk distribution, and trend data.
    """
    users_col = get_users_collection()
    assessments_col = get_assessments_collection()
    sessions_col = get_sessions_collection()
    
    # Total counts
    total_users = await users_col.count_documents({})
    total_assessments = await assessments_col.count_documents({})
    total_sessions = await sessions_col.count_documents({})
    
    # Risk level distribution
    risk_pipeline = [
        {"$group": {"_id": "$risk_level", "count": {"$sum": 1}}}
    ]
    risk_cursor = assessments_col.aggregate(risk_pipeline)
    risk_dist = {}
    async for item in risk_cursor:
        risk_dist[item["_id"]] = item["count"]
    
    # Recent assessments (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_count = await assessments_col.count_documents({"created_at": {"$gte": week_ago}})
    
    # Average risk score
    avg_pipeline = [{"$group": {"_id": None, "avg_score": {"$avg": "$risk_score"}}}]
    avg_cursor = assessments_col.aggregate(avg_pipeline)
    avg_score = 0
    async for item in avg_cursor:
        avg_score = round(item.get("avg_score", 0), 2)
    
    # Emotion distribution
    emotion_pipeline = [
        {"$group": {"_id": "$dominant_emotion", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 6}
    ]
    emotion_cursor = assessments_col.aggregate(emotion_pipeline)
    emotion_dist = {}
    async for item in emotion_cursor:
        if item["_id"]:
            emotion_dist[item["_id"]] = item["count"]
    
    return {
        "total_users": total_users,
        "total_assessments": total_assessments,
        "total_sessions": total_sessions,
        "recent_assessments_7d": recent_count,
        "average_risk_score": avg_score,
        "risk_distribution": {
            "Low": risk_dist.get("Low", 0),
            "Moderate": risk_dist.get("Moderate", 0),
            "High": risk_dist.get("High", 0)
        },
        "emotion_distribution": emotion_dist
    }


@router.get("/users")
async def get_all_users(skip: int = 0, limit: int = 20, admin=Depends(get_admin_user)):
    """List all registered users (paginated)."""
    users_col = get_users_collection()
    
    cursor = users_col.find(
        {},
        {"hashed_password": 0}  # Never return password hash
    ).skip(skip).limit(limit).sort("created_at", -1)
    
    users = []
    async for user in cursor:
        user["_id"] = str(user["_id"])
        users.append(user)
    
    total = await users_col.count_documents({})
    return {"users": users, "total": total, "skip": skip, "limit": limit}


@router.get("/assessments")
async def get_all_assessments(
    risk_level: str = None,
    skip: int = 0,
    limit: int = 20,
    admin=Depends(get_admin_user)
):
    """List all assessments with optional risk level filter."""
    assessments_col = get_assessments_collection()
    
    query = {}
    if risk_level:
        query["risk_level"] = risk_level
    
    cursor = assessments_col.find(
        query,
        {"answers": 0}  # Hide raw answers for privacy
    ).skip(skip).limit(limit).sort("created_at", -1)
    
    assessments = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        assessments.append(doc)
    
    total = await assessments_col.count_documents(query)
    return {"assessments": assessments, "total": total}
