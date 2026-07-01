"""
Model training module for Fake Profile Detection
Trains separate Random Forest + Decision Tree models per platform
"""
import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, classification_report
)
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import warnings
warnings.filterwarnings("ignore")

# Features used per platform (subset of 77 total columns)
COMMON_FEATURES = [
    "username_length", "username_digit_count", "username_has_special_char",
    "full_name_length", "full_name_word_count", "has_profile_pic",
    "is_private", "is_verified", "bio_length", "bio_word_count",
    "bio_has_url", "bio_has_phone", "bio_has_emoji",
    "followers_count", "following_count", "posts_count",
    "follower_following_ratio", "posts_per_follower", "following_per_follower",
    "avg_likes_per_post", "avg_comments_per_post", "engagement_rate",
    "account_age_days", "days_since_last_post", "posts_per_month",
    "posting_frequency_score", "avg_caption_length", "avg_hashtag_count",
    "avg_mention_count", "uses_generic_captions", "repeated_hashtag_ratio",
    "mutual_followers_count", "blocked_by_count", "spam_report_count",
    "similar_accounts_flagged", "login_frequency_score", "unusual_login_location",
    "bot_activity_score", "purchased_followers_score",
    "username_changes", "profile_pic_changes",
]

INSTAGRAM_FEATURES = COMMON_FEATURES + [
    "highlights_count", "tagged_posts_count", "avg_views_per_reel",
    "stories_per_week", "reels_count", "igtv_count",
    "shopping_posts", "collab_posts", "live_sessions_count",
    "external_url_changes",
]

FACEBOOK_FEATURES = COMMON_FEATURES + [
    "friends_count", "groups_joined", "pages_liked",
    "events_attended", "check_ins_count", "reviews_count",
    "photos_count", "videos_count", "shares_count",
    "reactions_given", "cover_photo_changes",
]

YOUTUBE_FEATURES = COMMON_FEATURES + [
    "total_views", "video_count", "avg_video_duration_sec",
    "avg_video_likes", "avg_video_dislikes", "avg_video_comments",
    "avg_video_views", "playlists_count", "community_posts_count",
    "shorts_count", "has_channel_art", "channel_keywords_count",
    "about_section_length",
]

PLATFORM_FEATURES = {
    "instagram": INSTAGRAM_FEATURES,
    "facebook": FACEBOOK_FEATURES,
    "youtube": YOUTUBE_FEATURES,
}

MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
DATASET_PATH = os.path.join(os.path.dirname(__file__), "..", "dataset", "fake_social_media_accounts.csv")


def get_feature_list(platform: str):
    return PLATFORM_FEATURES.get(platform.lower(), COMMON_FEATURES)


def train_models():
    os.makedirs(MODELS_DIR, exist_ok=True)
    df = pd.read_csv(DATASET_PATH)
    results = {}

    for platform in ["instagram", "facebook", "youtube"]:
        print(f"\n{'='*50}")
        print(f"Training models for: {platform.upper()}")
        platform_df = df[df["platform"] == platform].copy()
        features = get_feature_list(platform)

        # Keep only features that exist in dataset
        available_features = [f for f in features if f in platform_df.columns]
        X = platform_df[available_features].fillna(0)
        y = platform_df["label"]

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        # Random Forest
        rf_model = RandomForestClassifier(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1
        )
        rf_model.fit(X_train, y_train)
        rf_pred = rf_model.predict(X_test)
        rf_proba = rf_model.predict_proba(X_test)

        # Decision Tree
        dt_model = DecisionTreeClassifier(
            max_depth=12,
            min_samples_split=10,
            min_samples_leaf=5,
            class_weight="balanced",
            random_state=42
        )
        dt_model.fit(X_train, y_train)
        dt_pred = dt_model.predict(X_test)

        rf_acc = accuracy_score(y_test, rf_pred)
        rf_prec = precision_score(y_test, rf_pred)
        rf_rec = recall_score(y_test, rf_pred)
        rf_f1 = f1_score(y_test, rf_pred)
        cm = confusion_matrix(y_test, rf_pred).tolist()

        print(f"  RF  -> Acc: {rf_acc:.4f} | Prec: {rf_prec:.4f} | Rec: {rf_rec:.4f} | F1: {rf_f1:.4f}")

        # Feature importances
        feature_importances = dict(zip(
            available_features,
            rf_model.feature_importances_.tolist()
        ))
        top_features = sorted(feature_importances.items(), key=lambda x: x[1], reverse=True)[:10]

        # Save models
        joblib.dump(rf_model, os.path.join(MODELS_DIR, f"rf_{platform}.pkl"))
        joblib.dump(dt_model, os.path.join(MODELS_DIR, f"dt_{platform}.pkl"))

        results[platform] = {
            "accuracy": round(rf_acc, 4),
            "precision": round(rf_prec, 4),
            "recall": round(rf_rec, 4),
            "f1_score": round(rf_f1, 4),
            "confusion_matrix": cm,
            "feature_count": len(available_features),
            "training_samples": len(X_train),
            "test_samples": len(X_test),
            "top_features": top_features,
            "features": available_features,
        }

    # Save metrics
    with open(os.path.join(MODELS_DIR, "metrics.json"), "w") as f:
        json.dump(results, f, indent=2)

    print(f"\n✅ All models saved to {MODELS_DIR}")
    return results


def load_model(platform: str):
    model_path = os.path.join(MODELS_DIR, f"rf_{platform}.pkl")
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model not found for {platform}. Train first via /train endpoint.")
    return joblib.load(model_path)


def predict(platform: str, features: dict):
    model = load_model(platform)
    feature_list = get_feature_list(platform)
    # Build feature vector, fill missing with 0
    X = np.array([[features.get(f, 0) for f in feature_list]])
    pred = model.predict(X)[0]
    proba = model.predict_proba(X)[0]
    confidence = float(proba[pred])

    # Generate reasons
    reasons = generate_reasons(platform, features, pred)

    return {
        "prediction": "Fake" if pred == 1 else "Real",
        "label": int(pred),
        "confidence": round(confidence, 4),
        "reasons": reasons,
    }


def generate_reasons(platform: str, features: dict, pred: int) -> list:
    reasons = []
    if pred == 0:  # Real
        if features.get("is_verified", 0):
            reasons.append("✅ Verified account")
        if features.get("engagement_rate", 0) > 0.02:
            reasons.append("✅ Healthy engagement rate")
        if features.get("account_age_days", 0) > 365:
            reasons.append("✅ Established account age")
        if features.get("posts_count", 0) > 20:
            reasons.append("✅ Consistent posting history")
        if features.get("has_profile_pic", 0):
            reasons.append("✅ Has profile picture")
        if not reasons:
            reasons.append("✅ Normal activity patterns detected")
    else:  # Fake
        if features.get("posts_count", 999) < 5:
            reasons.append("⚠️ Very low number of posts")
        if features.get("follower_following_ratio", 1) < 0.05:
            reasons.append("⚠️ High following vs followers ratio")
        if not features.get("has_profile_pic", 1):
            reasons.append("⚠️ No profile picture")
        if features.get("account_age_days", 999) < 90:
            reasons.append("⚠️ Very new account")
        if features.get("bot_activity_score", 0) > 0.6:
            reasons.append("⚠️ High bot activity score")
        if features.get("purchased_followers_score", 0) > 0.5:
            reasons.append("⚠️ Possible purchased followers")
        if features.get("username_digit_count", 0) > 5:
            reasons.append("⚠️ Suspicious username pattern")
        if features.get("engagement_rate", 1) < 0.002:
            reasons.append("⚠️ Extremely low engagement rate")
        if features.get("spam_report_count", 0) > 3:
            reasons.append("⚠️ Multiple spam reports")
        if not reasons:
            reasons.append("⚠️ Suspicious activity patterns detected")
    return reasons


if __name__ == "__main__":
    train_models()
