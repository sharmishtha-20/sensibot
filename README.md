# 🧠 Sensibot – Mental Wellness Check-in & Support System

> A full-stack wellness check-in app with a guided questionnaire, lightweight lexicon-based text indicators, and transparent answer-based scoring. It is not a clinical or diagnostic tool.

---

## 📁 Project Structure

```
sensibot/
├── frontend/                  # React.js + Tailwind CSS
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── auth/          # Login, Signup forms
│   │   │   ├── chat/          # Chatbot UI
│   │   │   ├── dashboard/     # User dashboard & results
│   │   │   └── admin/         # Admin analytics panel
│   │   ├── pages/             # Route pages
│   │   ├── hooks/             # Custom React hooks
│   │   ├── utils/             # API calls, helpers
│   │   └── styles/            # Global CSS
│   ├── package.json
│   └── tailwind.config.js
│
├── backend/                   # Python FastAPI
│   ├── main.py                # App entry point
│   ├── config.py              # Environment config
│   ├── database.py            # MongoDB connection
│   ├── routers/
│   │   ├── auth.py            # /auth endpoints
│   │   ├── chat.py            # /chat endpoints
│   │   ├── assessment.py      # /assessment endpoints
│   │   └── admin.py           # /admin endpoints
│   ├── models/
│   │   ├── user.py            # User schema
│   │   ├── session.py         # Chat session schema
│   │   └── assessment.py      # Assessment result schema
│   ├── services/
│   │   ├── nlp_service.py     # Lightweight lexicon-based text analysis
│   │   ├── risk_scorer.py     # Hybrid risk algorithm
│   │   └── suggestions.py     # Personalized suggestions
│   ├── middleware/
│   │   └── auth_middleware.py # JWT verification
│   ├── requirements.txt
│   └── .env.example
│
└── docs/
    ├── architecture.md
    ├── api_design.md
    └── db_schema.md
```

---

## 🚀 Quick Start

### Prerequisites
- Node.js v18+
- Python 3.10+
- MongoDB Atlas account (free tier works)

### Step 1 — Clone & Setup
```bash
git clone https://github.com/yourname/sensibot.git
cd sensibot
```

### Step 2 — Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Copy and fill environment variables
cp .env.example .env
# Edit .env with your MongoDB URI, JWT secret

# Run backend
uvicorn main:app --reload --port 8000
```

### Step 3 — Frontend Setup
```bash
cd frontend
npm install
cp .env.example .env.local
# Set VITE_API_URL=http://localhost:8000

npm run dev
```

### Step 4 — Open Browser
- Frontend: http://localhost:5173
- Backend API docs: http://localhost:8000/docs

---

## 🔑 Environment Variables

### Backend `.env`
```
MONGODB_URI=mongodb+srv://user:pass@cluster.mongodb.net/sensibot
JWT_SECRET=your_super_secret_key_here
JWT_EXPIRE_HOURS=24
ALLOWED_ORIGINS=http://localhost:5173
```

### Frontend `.env.local`
```
VITE_API_URL=http://localhost:8000
```

---

## 🌐 Deployment

### Backend → Render.com
1. Push backend folder to GitHub
2. Create new Web Service on Render
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables in Render dashboard

### Frontend → Vercel
1. Push frontend folder to GitHub
2. Import project on Vercel
3. Set `VITE_API_URL` to your Render backend URL
4. Deploy!
