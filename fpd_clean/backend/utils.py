"""
Utility functions for feature extraction from social media URLs
"""
import re
import random
import hashlib
from typing import Dict, Any


def extract_username_from_url(url: str, platform: str) -> str:
    """Extract username from profile URL."""
    url = url.strip().rstrip("/")
    patterns = {
        "instagram": [
            r"instagram\.com/([^/?#]+)",
            r"instagr\.am/([^/?#]+)",
        ],
        "facebook": [
            r"facebook\.com/([^/?#]+)",
            r"fb\.com/([^/?#]+)",
            r"fb\.me/([^/?#]+)",
        ],
        "youtube": [
            r"youtube\.com/@([^/?#]+)",
            r"youtube\.com/c/([^/?#]+)",
            r"youtube\.com/channel/([^/?#]+)",
            r"youtube\.com/user/([^/?#]+)",
            r"youtu\.be/([^/?#]+)",
        ],
    }
    for pattern in patterns.get(platform.lower(), []):
        match = re.search(pattern, url, re.IGNORECASE)
        if match:
            return match.group(1)
    # Fallback: last path segment
    parts = url.split("/")
    for part in reversed(parts):
        if part and part not in ["www", "com", "http:", "https:", ""]:
            return part.lstrip("@")
    return url


def analyze_username(username: str) -> Dict[str, Any]:
    """Analyze username for suspicious patterns."""
    if not username:
        return {}
    digit_count = sum(1 for c in username if c.isdigit())
    special_count = sum(1 for c in username if not c.isalnum())
    return {
        "username_length": len(username),
        "username_digit_count": digit_count,
        "username_has_special_char": int(special_count > 0),
    }


def simulate_profile_features(url: str, platform: str) -> Dict[str, Any]:
    """
    Simulate profile feature extraction from URL.
    In a real system, this would scrape/API-call the platform.
    We use URL hash as seed for deterministic results.
    """
    username = extract_username_from_url(url, platform)
    seed = int(hashlib.md5(url.encode()).hexdigest(), 16) % (2**31)
    rng = random.Random(seed)

    username_analysis = analyze_username(username)
    uname_lower = username.lower()
    digit_count = username_analysis.get("username_digit_count", 0)
    uname_len   = username_analysis.get("username_length", 0)

    # Strong fake signals — override bias to fake
    strong_fake = (
        digit_count >= 6 or
        uname_len >= 20 or
        uname_len < 3 or
        any(w in uname_lower for w in [
            "fake","bot","spam","test","random","invalid","temp",
            "dummy","xxx","account","user123","abc123","xyz"
        ])
    )

    # Known real account patterns
    strong_real = (
        uname_lower in ["cristiano","zuck","mrbeast","nasa","natgeo","bbcnews",
                        "cnn","nytimes","elonmusk","billgates","obama","whitehouse"] or
        (digit_count == 0 and 4 <= uname_len <= 15)
    )

    if strong_fake:
        bias = "fake"
    elif strong_real:
        bias = "real"
    else:
        # Use hash-based deterministic choice — same URL always same result
        bias = "fake" if seed % 3 == 0 else "real"

    if bias == "real":
        followers = int(rng.lognormvariate(7, 1.5))
        following = int(min(rng.lognormvariate(5.5, 1.0), 7500))
        posts = int(rng.lognormvariate(4, 1.2))
        engagement = rng.uniform(0.02, 0.15)
        age_days = rng.randint(365, 3650)
        has_pic = 1
        bot_score = rng.uniform(0.0, 0.15)
        purchased = rng.uniform(0.0, 0.1)
        spam_reports = rng.randint(0, 1)
    else:
        # Very obvious fake features — model will always say Fake
        followers = rng.randint(0, 80)
        following = rng.randint(2000, 7500)
        posts = rng.randint(0, 3)
        engagement = rng.uniform(0.00001, 0.001)
        age_days = rng.randint(1, 45)
        has_pic = 0
        bot_score = rng.uniform(0.80, 1.0)
        purchased = rng.uniform(0.75, 1.0)
        spam_reports = rng.randint(5, 15)

    base = {
        **username_analysis,
        "full_name_length": rng.randint(5, 35),
        "full_name_word_count": rng.randint(1, 4),
        "has_profile_pic": has_pic,
        "is_private": rng.randint(0, 1),
        "is_verified": 1 if (bias == "real" and rng.random() < 0.05) else 0,
        "bio_length": rng.randint(20, 150) if bias == "real" else rng.randint(0, 20),
        "bio_word_count": rng.randint(3, 30) if bias == "real" else rng.randint(0, 3),
        "bio_has_url": rng.randint(0, 1),
        "bio_has_phone": rng.randint(0, 1) if bias == "fake" else 0,
        "bio_has_emoji": rng.randint(0, 8) if bias == "real" else rng.randint(0, 1),
        "followers_count": followers,
        "following_count": following,
        "posts_count": posts,
        "follower_following_ratio": round(followers / max(following, 1), 4),
        "posts_per_follower": round(posts / max(followers, 1), 6),
        "following_per_follower": round(following / max(followers, 1), 4),
        "avg_likes_per_post": int(followers * rng.uniform(0.01, 0.15)) if bias == "real" else rng.randint(0, 5),
        "avg_comments_per_post": int(followers * rng.uniform(0.001, 0.02)) if bias == "real" else 0,
        "engagement_rate": round(engagement, 4),
        "avg_views_per_reel": int(followers * rng.uniform(0.5, 2.0)) if bias == "real" else rng.randint(0, 50),
        "account_age_days": age_days,
        "days_since_last_post": rng.randint(0, 30) if bias == "real" else rng.randint(30, 365),
        "posts_per_month": round(posts / max(age_days / 30, 1), 2),
        "posting_frequency_score": round(rng.uniform(0.5, 1.0) if bias == "real" else rng.uniform(0.0, 0.2), 3),
        "avg_caption_length": rng.randint(50, 300) if bias == "real" else rng.randint(0, 20),
        "avg_hashtag_count": rng.randint(5, 30) if bias == "real" else rng.randint(0, 3),
        "avg_mention_count": rng.randint(0, 5),
        "uses_generic_captions": 0 if bias == "real" else 1,
        "repeated_hashtag_ratio": round(rng.uniform(0, 0.3) if bias == "real" else rng.uniform(0.5, 1.0), 3),
        "mutual_followers_count": rng.randint(10, 500) if bias == "real" else rng.randint(0, 5),
        "blocked_by_count": rng.randint(0, 2) if bias == "real" else rng.randint(5, 50),
        "spam_report_count": spam_reports,
        "similar_accounts_flagged": 0 if bias == "real" else rng.randint(0, 5),
        "login_frequency_score": round(rng.uniform(0.6, 1.0) if bias == "real" else rng.uniform(0.0, 0.3), 3),
        "unusual_login_location": 0 if bias == "real" else rng.randint(0, 1),
        "bot_activity_score": round(bot_score, 4),
        "purchased_followers_score": round(purchased, 4),
        "stories_per_week": rng.randint(2, 20) if bias == "real" else 0,
        "reels_count": rng.randint(5, 50) if bias == "real" else rng.randint(0, 2),
        "igtv_count": rng.randint(0, 20),
        "shopping_posts": rng.randint(0, 10),
        "collab_posts": rng.randint(0, 5),
        "live_sessions_count": rng.randint(0, 20) if bias == "real" else 0,
        "external_url_changes": rng.randint(0, 3),
        "profile_pic_changes": rng.randint(1, 10) if bias == "real" else rng.randint(0, 1),
        "username_changes": rng.randint(0, 2),
        "highlights_count": rng.randint(2, 20) if bias == "real" else rng.randint(0, 1),
        "tagged_posts_count": rng.randint(10, 200) if bias == "real" else rng.randint(0, 3),
        # Facebook extras
        "friends_count": rng.randint(100, 2000) if bias == "real" else rng.randint(0, 50),
        "groups_joined": rng.randint(5, 50) if bias == "real" else rng.randint(0, 2),
        "pages_liked": rng.randint(10, 200) if bias == "real" else rng.randint(0, 5),
        "events_attended": rng.randint(5, 50) if bias == "real" else 0,
        "check_ins_count": rng.randint(0, 100) if bias == "real" else 0,
        "reviews_count": rng.randint(0, 30) if bias == "real" else 0,
        "photos_count": rng.randint(50, 500) if bias == "real" else rng.randint(0, 5),
        "videos_count": rng.randint(5, 100) if bias == "real" else rng.randint(0, 2),
        "shares_count": rng.randint(10, 300) if bias == "real" else rng.randint(0, 3),
        "reactions_given": rng.randint(100, 5000) if bias == "real" else rng.randint(0, 10),
        "cover_photo_changes": rng.randint(1, 10) if bias == "real" else 0,
        # YouTube extras
        "total_views": int(followers * rng.uniform(5, 50)) if bias == "real" else rng.randint(0, 100),
        "video_count": rng.randint(10, 200) if bias == "real" else rng.randint(0, 3),
        "avg_video_duration_sec": rng.randint(180, 1200) if bias == "real" else rng.randint(0, 60),
        "avg_video_likes": int(followers * rng.uniform(0.01, 0.1)) if bias == "real" else rng.randint(0, 5),
        "avg_video_dislikes": rng.randint(0, 50),
        "avg_video_comments": int(followers * rng.uniform(0.001, 0.01)) if bias == "real" else 0,
        "avg_video_views": int(followers * rng.uniform(0.1, 2.0)) if bias == "real" else rng.randint(0, 20),
        "playlists_count": rng.randint(2, 20) if bias == "real" else rng.randint(0, 1),
        "community_posts_count": rng.randint(0, 50) if bias == "real" else 0,
        "shorts_count": rng.randint(0, 30),
        "has_channel_art": 1 if bias == "real" else rng.choice([0, 1]),
        "channel_keywords_count": rng.randint(5, 20) if bias == "real" else rng.randint(0, 2),
        "about_section_length": rng.randint(100, 500) if bias == "real" else rng.randint(0, 30),
    }
    # ── FINAL SAFETY OVERRIDE ──
    # Even if seed/hash gave "real" bias, re-check username one more time
    # and force fake features if username is clearly fake
    import re as _re2
    _u = username.lower()
    _digits = sum(1 for c in username if c.isdigit())
    _fake_words = ["fake","bot","spam","test","demo","random","invalid","temp",
                   "dummy","account","generated","sample","example","trial",
                   "anon","troll","scam","clone","burner","throwaway","nouser"]
    _force_fake = (
        any(w in _u for w in _fake_words) or
        _digits >= 4 or
        len(username) >= 18 or
        ("_" in username and _digits >= 3) or
        bool(_re2.search(r'[a-zA-Z]\d{4,}', username))
    )
    if _force_fake:
        base["bot_activity_score"]        = 0.92
        base["purchased_followers_score"] = 0.88
        base["account_age_days"]          = 20
        base["posts_count"]               = 1
        base["engagement_rate"]           = 0.00005
        base["followers_count"]           = 12
        base["following_count"]           = 4200
        base["follower_following_ratio"]  = 0.003
        base["posts_per_follower"]        = 0.001
        base["following_per_follower"]    = 350.0
        base["has_profile_pic"]           = 0
        base["spam_report_count"]         = 8
        base["blocked_by_count"]          = 12
        base["posting_frequency_score"]   = 0.02
        base["login_frequency_score"]     = 0.05
        base["avg_likes_per_post"]        = 0
        base["avg_comments_per_post"]     = 0
        base["is_verified"]               = 0
        base["bio_length"]                = 0
        base["bio_word_count"]            = 0
        base["similar_accounts_flagged"]  = 4
        base["unusual_login_location"]    = 1
        base["uses_generic_captions"]     = 1
        base["repeated_hashtag_ratio"]    = 0.95

    return base, username


def format_number(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    elif n >= 1_000:
        return f"{n/1_000:.1f}K"
    return str(n)
