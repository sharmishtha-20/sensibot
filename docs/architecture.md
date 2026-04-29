# 🏗️ System Architecture — Sensibot

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        USER'S BROWSER                        │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐  │
│  │              React.js Frontend (Vite)                  │  │
│  │                                                        │  │
│  │  LandingPage  →  Auth  →  Dashboard  →  Chat  →  Result│  │
│  │                                                        │  │
│  │  useAuth Hook (JWT stored in localStorage)             │  │
│  │  Axios (attaches Bearer token to all requests)         │  │
│  └────────────────────────┬───────────────────────────────┘  │
└───────────────────────────┼─────────────────────────────────┘
                            │ HTTPS REST API
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              Python FastAPI Backend (Render.com)             │
│                                                              │
│  main.py  →  CORS Middleware  →  Routers                     │
│                                                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │/auth     │  │/chat     │  │/assessment│  │/admin    │    │
│  │signup    │  │start     │  │analyze   │  │stats     │    │
│  │login     │  │message   │  │result    │  │users     │    │
│  │me        │  │session   │  │history   │  │assessments│   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
│                                                              │
│  JWT Middleware → bcrypt → Services Layer                    │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                  Services Layer                      │    │
│  │                                                      │    │
│  │  nlp_service.py    risk_scorer.py   suggestions.py   │    │
│  │  ┌─────────────┐   ┌─────────────┐                  │    │
│  │  │ HuggingFace │   │ Hybrid Risk │                   │    │
│  │  │ Transformers│   │ Algorithm   │                   │    │
│  │  │             │   │             │                   │    │
│  │  │ Sentiment   │   │ 40% Sentiment│                  │    │
│  │  │ Analysis    │   │ 40% Keywords │                  │    │
│  │  │ Emotion     │   │ 20% Emotion  │                  │    │
│  │  │ Detection   │   │              │                  │    │
│  │  └─────────────┘   └─────────────┘                  │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
│                          │                                   │
│                          ▼                                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              Motor (Async MongoDB Driver)             │   │
│  └─────────────────────────┬────────────────────────────┘   │
└────────────────────────────┼────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                    MongoDB Atlas (Cloud)                      │
│                                                              │
│  ┌──────────────┐  ┌───────────────┐  ┌──────────────────┐  │
│  │    users     │  │ chat_sessions │  │   assessments    │  │
│  │              │  │               │  │                  │  │
│  │ _id          │  │ _id           │  │ _id              │  │
│  │ name         │  │ session_id    │  │ user_id          │  │
│  │ email        │  │ user_id       │  │ session_id       │  │
│  │ hashed_pw    │  │ answers[]     │  │ risk_score       │  │
│  │ role         │  │ current_q     │  │ risk_level       │  │
│  │ created_at   │  │ is_complete   │  │ suggestions[]    │  │
│  └──────────────┘  └───────────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## 🗄️ Database Schema

### Collection: `users`
```json
{
  "_id": "ObjectId",
  "name": "Alice Smith",
  "email": "alice@example.com",
  "hashed_password": "$2b$12$...",
  "role": "user | admin",
  "created_at": "ISODate",
  "is_active": true
}
```

### Collection: `chat_sessions`
```json
{
  "_id": "ObjectId",
  "session_id": "uuid-string",
  "user_id": "ObjectId → users._id",
  "answers": ["I've been feeling okay...", "About a 6..."],
  "current_question": 5,
  "is_complete": false,
  "created_at": "ISODate",
  "completed_at": "ISODate"
}
```

### Collection: `assessments`
```json
{
  "_id": "ObjectId",
  "user_id": "ObjectId → users._id",
  "session_id": "uuid-string → chat_sessions.session_id",
  "answers": ["...", "..."],
  "sentiment_scores": [-0.45, -0.12, 0.23],
  "emotions_detected": ["sadness", "fear", "neutral"],
  "emotion_distribution": {"sadness": 4, "neutral": 3},
  "dominant_emotion": "sadness",
  "keywords_found": ["anxious", "stressed"],
  "high_risk_keywords": [],
  "risk_score": 52.3,
  "risk_level": "Moderate",
  "component_scores": {"sentiment": 60.0, "keyword": 45.0, "emotion": 72.0},
  "explanation": "...",
  "suggestions": ["🧘 Practice mindfulness...", "💬 Talk to a counselor..."],
  "created_at": "ISODate"
}
```

---

## 🔌 API Design

### Auth Endpoints
```
POST /auth/signup        Body: {name, email, password}       → {access_token, user}
POST /auth/login         Body: {email, password}              → {access_token, user}
GET  /auth/me            Header: Bearer token                 → {user}
```

### Chat Endpoints
```
GET  /chat/start                         → {message, question_index, total}
POST /chat/message       Body: {session_id?, message, question_index}  → {session_id, bot_message, is_complete}
GET  /chat/session/{id}                  → {session_doc}
```

### Assessment Endpoints
```
POST /assessment/analyze/{session_id}    → {assessment_id, risk_level, suggestions, ...}
GET  /assessment/result/{id}             → {full_result}
GET  /assessment/history                 → {assessments[]}
```

### Admin Endpoints (requires role=admin)
```
GET  /admin/stats                        → {total_users, risk_distribution, ...}
GET  /admin/users?skip=0&limit=20        → {users[]}
GET  /admin/assessments?risk_level=High  → {assessments[]}
```

---

## 🤖 NLP Pipeline

```
User Answer Text
      │
      ▼
┌─────────────────┐
│ Sentiment Model │  cardiffnlp/twitter-roberta-base-sentiment-latest
│                 │  → positive / negative / neutral
│                 │  → score: -1.0 to +1.0
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Emotion Model  │  bhadresh-savani/distilbert-base-uncased-emotion
│                 │  → joy / sadness / anger / fear / disgust / surprise
│                 │  → confidence: 0.0 to 1.0
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Keyword Scanner │  Pattern matching against 3-tier keyword lists
│                 │  → high_risk / moderate / low keywords found
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│      Hybrid Risk Scorer         │
│                                 │
│  score = 0.40 × sentiment_risk  │
│        + 0.40 × keyword_risk    │
│        + 0.20 × emotion_risk    │
│                                 │
│  0–35  → LOW                    │
│  36–65 → MODERATE               │
│  66+   → HIGH                   │
└─────────────────────────────────┘
         │
         ▼
Personalized Suggestions (by risk + emotion + keywords)
```
