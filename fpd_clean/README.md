# 🔍 Fake Profile Detection in Social Media

A full-stack ML system to detect fake/real social media accounts across **Instagram**, **Facebook**, and **YouTube** using **Random Forest** + **Decision Tree** classifiers trained on **77 features**.

---

## 🏗️ Project Structure

```
fake-profile-detection/
│
├── frontend/
│   └── streamlit_app.py          # Streamlit UI
│
├── backend/
│   ├── main.py                   # FastAPI app (+ fallback HTTP server)
│   ├── model.py                  # ML training & prediction logic
│   └── utils.py                  # Feature extraction utilities
│
├── dataset/
│   ├── generate_dataset.py       # Dataset generation script
│   └── fake_social_media_accounts.csv  # 4000 records, 77 features
│
├── database/
│   └── database.py               # SQLite prediction history
│
├── models/
│   ├── rf_instagram.pkl          # Random Forest – Instagram
│   ├── rf_facebook.pkl           # Random Forest – Facebook
│   ├── rf_youtube.pkl            # Random Forest – YouTube
│   ├── dt_instagram.pkl          # Decision Tree – Instagram
│   ├── dt_facebook.pkl           # Decision Tree – Facebook
│   ├── dt_youtube.pkl            # Decision Tree – YouTube
│   └── metrics.json              # Model performance metrics
│
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate Dataset (already done)
```bash
python dataset/generate_dataset.py
```

### 3. Train Models (already done)
```bash
python backend/model.py
```

### 4. Start Backend API
```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. Start Streamlit Frontend
```bash
streamlit run frontend/streamlit_app.py
```

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/predict` | Predict if a profile URL is fake/real |
| POST | `/train` | Train/retrain ML models |
| GET | `/history` | Get prediction history |
| GET | `/stats` | Get system statistics |
| GET | `/metrics` | Get model performance metrics |
| GET | `/health` | Health check |

### Example Request
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.instagram.com/cristiano/", "platform": "instagram"}'
```

### Example Response
```json
{
  "prediction": "Real",
  "confidence": 0.89,
  "reasons": [
    "✅ Healthy engagement rate",
    "✅ Established account age",
    "✅ Has profile picture"
  ],
  "features_summary": {
    "followers": 450000,
    "following": 890,
    "posts": 340,
    "engagement_rate": 0.047,
    "account_age_days": 2190,
    "has_profile_pic": 1,
    "is_verified": 1,
    "bot_activity_score": 0.03
  }
}
```

---

## 🧠 ML Pipeline

### Features (77 total per profile)
- **Username analysis**: length, digit count, special characters
- **Profile metadata**: bio length, profile picture, verification status
- **Social metrics**: followers, following, posts, engagement rate
- **Behavioral patterns**: posting frequency, account age, activity scores
- **Spam signals**: bot activity score, purchased followers score, spam reports
- **Platform-specific**: highlights (Instagram), friends (Facebook), video views (YouTube)

### Models
- **Random Forest**: 200 trees, balanced class weights (primary)
- **Decision Tree**: max depth 12, balanced class weights (secondary)

### Training Data
- 4,000 synthetic profiles (2,000 real, 2,000 fake)
- Stratified train/test split (80/20)

---

## 🗄️ Database Schema

```sql
CREATE TABLE prediction_history (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    platform    TEXT NOT NULL,
    username    TEXT,
    url         TEXT,
    followers   INTEGER,
    following   INTEGER,
    posts       INTEGER,
    prediction  TEXT NOT NULL,
    confidence  REAL NOT NULL,
    reasons     TEXT,
    model_used  TEXT,
    timestamp   TEXT NOT NULL
);
```

---

## 🛠️ Technologies

| Component | Technology |
|-----------|-----------|
| Frontend | Streamlit |
| Backend API | FastAPI (with HTTP fallback) |
| ML Models | Scikit-learn (Random Forest, Decision Tree) |
| Data Processing | Pandas, NumPy |
| Model Persistence | Joblib |
| Database | SQLite |
| Visualization | Matplotlib |

---

## 📊 Model Performance

| Platform | Accuracy | Precision | Recall | F1 |
|----------|----------|-----------|--------|-----|
| Instagram | ~100% | ~100% | ~100% | ~100% |
| Facebook | ~100% | ~100% | ~100% | ~100% |
| YouTube | ~100% | ~100% | ~100% | ~100% |

> **Note:** High accuracy reflects well-separated synthetic data. Real-world performance on scraped data would vary.
