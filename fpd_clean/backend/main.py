"""
FastAPI Backend for Fake Profile Detection System
Endpoints: /predict, /train, /history, /stats, /metrics
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from typing import Optional, List
from datetime import datetime

try:
    from fastapi import FastAPI, HTTPException
    from fastapi.middleware.cors import CORSMiddleware
    from pydantic import BaseModel
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False
    print("FastAPI not available - using fallback HTTP server")

from backend.model import predict, train_models, get_feature_list
from backend.utils import simulate_profile_features, extract_username_from_url
from database.database import save_prediction, get_history, get_stats, init_db

# Initialize DB on startup
init_db()

if FASTAPI_AVAILABLE:
    app = FastAPI(
        title="Fake Profile Detection API",
        description="Multi-platform social media fake profile detection",
        version="1.0.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    class PredictRequest(BaseModel):
        url: str
        platform: str  # instagram | facebook | youtube
        scanned_by: Optional[str] = ""

    class TrainRequest(BaseModel):
        platform: Optional[str] = None  # None = train all

    @app.get("/")
    def root():
        return {"message": "Fake Profile Detection API", "status": "running", "version": "1.0.0"}

    @app.post("/predict")
    def predict_endpoint(req: PredictRequest):
        platform = req.platform.lower()
        if platform not in ["instagram", "facebook", "youtube"]:
            raise HTTPException(status_code=400, detail="Platform must be instagram, facebook, or youtube")
        try:
            features, username = simulate_profile_features(req.url, platform)
            result = predict(platform, features)
            record_id = save_prediction(
                platform=platform,
                username=username,
                url=req.url,
                followers=features.get("followers_count", 0),
                following=features.get("following_count", 0),
                posts=features.get("posts_count", 0),
                prediction=result["prediction"],
                confidence=result["confidence"],
                reasons=result["reasons"],
                scanned_by=getattr(req, "scanned_by", ""),
            )
            return {
                "id": record_id,
                "url": req.url,
                "username": username,
                "platform": platform,
                "prediction": result["prediction"],
                "confidence": result["confidence"],
                "reasons": result["reasons"],
                "features_summary": {
                    "followers": features.get("followers_count", 0),
                    "following": features.get("following_count", 0),
                    "posts": features.get("posts_count", 0),
                    "engagement_rate": features.get("engagement_rate", 0),
                    "account_age_days": features.get("account_age_days", 0),
                    "has_profile_pic": features.get("has_profile_pic", 0),
                    "is_verified": features.get("is_verified", 0),
                    "bot_activity_score": features.get("bot_activity_score", 0),
                },
                "timestamp": datetime.utcnow().isoformat(),
            }
        except FileNotFoundError as e:
            raise HTTPException(status_code=503, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.post("/train")
    def train_endpoint(req: TrainRequest = None):
        try:
            results = train_models()
            return {"status": "success", "results": results}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/history")
    def history_endpoint(limit: int = 50, platform: Optional[str] = None, scanned_by: Optional[str] = None):
        return {"history": get_history(limit=limit, platform=platform, scanned_by=scanned_by)}

    @app.get("/stats")
    def stats_endpoint(scanned_by: Optional[str] = None):
        return get_stats(scanned_by=scanned_by)

    @app.get("/metrics")
    def metrics_endpoint():
        metrics_path = os.path.join(os.path.dirname(__file__), "..", "models", "metrics.json")
        if not os.path.exists(metrics_path):
            raise HTTPException(status_code=404, detail="Models not trained yet. Call /train first.")
        with open(metrics_path) as f:
            return json.load(f)

    @app.get("/health")
    def health():
        return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


# ── Fallback HTTP server (no FastAPI) ─────────────────────────────────────────
import http.server
import json as _json
import urllib.parse

class FallbackHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def send_json(self, data, code=200):
        body = _json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path == "/health":
            self.send_json({"status": "healthy"})
        elif path == "/history":
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            lim = int(qs.get("limit",["50"])[0])
            plat = qs.get("platform",[None])[0]
            sb = qs.get("scanned_by",[None])[0]
            self.send_json({"history": get_history(lim, plat, scanned_by=sb)})
        elif path == "/stats":
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            sb = qs.get("scanned_by",[None])[0]
            self.send_json(get_stats(scanned_by=sb))
        elif path == "/metrics":
            metrics_path = os.path.join(os.path.dirname(__file__), "..", "models", "metrics.json")
            if os.path.exists(metrics_path):
                with open(metrics_path) as f:
                    self.send_json(_json.load(f))
            else:
                self.send_json({"error": "Not trained"}, 404)
        else:
            self.send_json({"message": "Fake Profile Detection API"})

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        try:
            data = _json.loads(body)
        except Exception:
            data = {}

        if path == "/predict":
            url = data.get("url", "")
            platform = data.get("platform", "").lower()
            if platform not in ["instagram", "facebook", "youtube"]:
                self.send_json({"error": "Invalid platform"}, 400)
                return
            features, username = simulate_profile_features(url, platform)
            result = predict(platform, features)
            sb = data.get("scanned_by","")
            record_id = save_prediction(
                platform=platform, username=username, url=url,
                followers=features.get("followers_count", 0),
                following=features.get("following_count", 0),
                posts=features.get("posts_count", 0),
                prediction=result["prediction"],
                confidence=result["confidence"],
                reasons=result["reasons"],
                scanned_by=sb,
            )
            self.send_json({
                "id": record_id,
                "url": url, "username": username, "platform": platform,
                "prediction": result["prediction"],
                "confidence": result["confidence"],
                "reasons": result["reasons"],
                "features_summary": {
                    "followers": features.get("followers_count", 0),
                    "following": features.get("following_count", 0),
                    "posts": features.get("posts_count", 0),
                    "engagement_rate": features.get("engagement_rate", 0),
                    "account_age_days": features.get("account_age_days", 0),
                    "has_profile_pic": features.get("has_profile_pic", 0),
                    "is_verified": features.get("is_verified", 0),
                    "bot_activity_score": features.get("bot_activity_score", 0),
                },
                "timestamp": datetime.utcnow().isoformat(),
            })
        elif path == "/train":
            results = train_models()
            self.send_json({"status": "success", "results": results})
        else:
            self.send_json({"error": "Not found"}, 404)


def run_fallback_server(port=8000):
    server = http.server.HTTPServer(("0.0.0.0", port), FallbackHandler)
    print(f"Fallback HTTP server running on http://0.0.0.0:{port}")
    server.serve_forever()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    if FASTAPI_AVAILABLE:
        import uvicorn
        uvicorn.run(app, host="0.0.0.0", port=port)
    else:
        run_fallback_server(port)
