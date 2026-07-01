"""
Dataset generator for Multi-Platform Social Media Fake Profile Detection
Generates synthetic dataset with 70+ features for Instagram, Facebook, YouTube
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)
N = 5000  # total samples

def generate_instagram(n_fake, n_real):
    records = []

    # FAKE Instagram accounts
    for _ in range(n_fake):
        followers = np.random.randint(50, 5000)
        following = np.random.randint(1000, 7500)
        posts = np.random.randint(0, 15)
        username_len = np.random.randint(15, 30)
        records.append({
            "platform": "instagram",
            # Profile basics
            "username_length": username_len,
            "username_digit_count": np.random.randint(3, 10),
            "username_has_special_char": np.random.choice([0, 1], p=[0.2, 0.8]),
            "full_name_length": np.random.randint(0, 8),
            "full_name_word_count": np.random.randint(0, 2),
            "has_profile_pic": np.random.choice([0, 1], p=[0.6, 0.4]),
            "is_private": np.random.choice([0, 1], p=[0.3, 0.7]),
            "is_verified": 0,
            "bio_length": np.random.randint(0, 30),
            "bio_word_count": np.random.randint(0, 5),
            "bio_has_url": np.random.choice([0, 1], p=[0.5, 0.5]),
            "bio_has_phone": np.random.choice([0, 1], p=[0.7, 0.3]),
            "bio_has_emoji": np.random.choice([0, 1], p=[0.6, 0.4]),
            # Counts
            "followers_count": followers,
            "following_count": following,
            "posts_count": posts,
            "highlights_count": np.random.randint(0, 3),
            "tagged_posts_count": np.random.randint(0, 5),
            # Ratios
            "follower_following_ratio": round(followers / max(following, 1), 4),
            "posts_per_follower": round(posts / max(followers, 1), 6),
            "following_per_follower": round(following / max(followers, 1), 4),
            # Engagement
            "avg_likes_per_post": np.random.randint(0, 20),
            "avg_comments_per_post": np.random.randint(0, 5),
            "engagement_rate": round(np.random.uniform(0, 0.01), 6),
            "avg_views_per_reel": np.random.randint(0, 200),
            # Account age & activity
            "account_age_days": np.random.randint(1, 180),
            "days_since_last_post": np.random.randint(30, 500),
            "posts_per_month": round(np.random.uniform(0, 1), 3),
            "posting_frequency_score": round(np.random.uniform(0, 0.3), 3),
            # Content quality
            "avg_caption_length": np.random.randint(0, 20),
            "avg_hashtag_count": np.random.randint(15, 30),
            "avg_mention_count": np.random.randint(0, 3),
            "uses_generic_captions": np.random.choice([0, 1], p=[0.2, 0.8]),
            "repeated_hashtag_ratio": round(np.random.uniform(0.5, 1.0), 3),
            # Network
            "mutual_followers_count": np.random.randint(0, 10),
            "blocked_by_count": np.random.randint(5, 100),
            "spam_report_count": np.random.randint(0, 20),
            "similar_accounts_flagged": np.random.randint(0, 5),
            # Behavior
            "login_frequency_score": round(np.random.uniform(0.1, 0.5), 3),
            "unusual_login_location": np.random.choice([0, 1], p=[0.3, 0.7]),
            "bot_activity_score": round(np.random.uniform(0.5, 1.0), 3),
            "purchased_followers_score": round(np.random.uniform(0.4, 1.0), 3),
            # Additional Instagram
            "stories_per_week": np.random.randint(0, 2),
            "reels_count": np.random.randint(0, 5),
            "igtv_count": 0,
            "shopping_posts": 0,
            "collab_posts": 0,
            "live_sessions_count": 0,
            "external_url_changes": np.random.randint(0, 3),
            "profile_pic_changes": np.random.randint(2, 10),
            "username_changes": np.random.randint(1, 5),
            "label": 1  # FAKE
        })

    # REAL Instagram accounts
    for _ in range(n_real):
        followers = np.random.randint(500, 100000)
        following = np.random.randint(100, 2000)
        posts = np.random.randint(20, 500)
        username_len = np.random.randint(5, 18)
        records.append({
            "platform": "instagram",
            "username_length": username_len,
            "username_digit_count": np.random.randint(0, 3),
            "username_has_special_char": np.random.choice([0, 1], p=[0.7, 0.3]),
            "full_name_length": np.random.randint(8, 30),
            "full_name_word_count": np.random.randint(2, 4),
            "has_profile_pic": np.random.choice([0, 1], p=[0.05, 0.95]),
            "is_private": np.random.choice([0, 1], p=[0.6, 0.4]),
            "is_verified": np.random.choice([0, 1], p=[0.9, 0.1]),
            "bio_length": np.random.randint(30, 150),
            "bio_word_count": np.random.randint(5, 25),
            "bio_has_url": np.random.choice([0, 1], p=[0.4, 0.6]),
            "bio_has_phone": np.random.choice([0, 1], p=[0.8, 0.2]),
            "bio_has_emoji": np.random.choice([0, 1], p=[0.3, 0.7]),
            "followers_count": followers,
            "following_count": following,
            "posts_count": posts,
            "highlights_count": np.random.randint(3, 20),
            "tagged_posts_count": np.random.randint(10, 100),
            "follower_following_ratio": round(followers / max(following, 1), 4),
            "posts_per_follower": round(posts / max(followers, 1), 6),
            "following_per_follower": round(following / max(followers, 1), 4),
            "avg_likes_per_post": np.random.randint(50, 5000),
            "avg_comments_per_post": np.random.randint(5, 200),
            "engagement_rate": round(np.random.uniform(0.01, 0.1), 6),
            "avg_views_per_reel": np.random.randint(500, 50000),
            "account_age_days": np.random.randint(365, 3000),
            "days_since_last_post": np.random.randint(0, 30),
            "posts_per_month": round(np.random.uniform(2, 30), 3),
            "posting_frequency_score": round(np.random.uniform(0.5, 1.0), 3),
            "avg_caption_length": np.random.randint(50, 300),
            "avg_hashtag_count": np.random.randint(3, 15),
            "avg_mention_count": np.random.randint(0, 5),
            "uses_generic_captions": np.random.choice([0, 1], p=[0.8, 0.2]),
            "repeated_hashtag_ratio": round(np.random.uniform(0.0, 0.4), 3),
            "mutual_followers_count": np.random.randint(20, 500),
            "blocked_by_count": np.random.randint(0, 5),
            "spam_report_count": np.random.randint(0, 2),
            "similar_accounts_flagged": 0,
            "login_frequency_score": round(np.random.uniform(0.5, 1.0), 3),
            "unusual_login_location": np.random.choice([0, 1], p=[0.9, 0.1]),
            "bot_activity_score": round(np.random.uniform(0.0, 0.2), 3),
            "purchased_followers_score": round(np.random.uniform(0.0, 0.2), 3),
            "stories_per_week": np.random.randint(2, 15),
            "reels_count": np.random.randint(5, 100),
            "igtv_count": np.random.randint(0, 20),
            "shopping_posts": np.random.randint(0, 30),
            "collab_posts": np.random.randint(0, 10),
            "live_sessions_count": np.random.randint(0, 20),
            "external_url_changes": np.random.randint(0, 2),
            "profile_pic_changes": np.random.randint(0, 3),
            "username_changes": np.random.randint(0, 2),
            "label": 0  # REAL
        })

    return records


def generate_facebook(n_fake, n_real):
    records = []

    for _ in range(n_fake):
        friends = np.random.randint(10, 200)
        records.append({
            "platform": "facebook",
            "username_length": np.random.randint(15, 30),
            "username_digit_count": np.random.randint(4, 12),
            "username_has_special_char": np.random.choice([0, 1], p=[0.2, 0.8]),
            "full_name_length": np.random.randint(0, 10),
            "full_name_word_count": np.random.randint(0, 2),
            "has_profile_pic": np.random.choice([0, 1], p=[0.5, 0.5]),
            "is_private": np.random.choice([0, 1], p=[0.4, 0.6]),
            "is_verified": 0,
            "bio_length": np.random.randint(0, 20),
            "bio_word_count": np.random.randint(0, 4),
            "bio_has_url": np.random.choice([0, 1], p=[0.4, 0.6]),
            "bio_has_phone": np.random.choice([0, 1], p=[0.6, 0.4]),
            "bio_has_emoji": np.random.choice([0, 1], p=[0.7, 0.3]),
            "followers_count": np.random.randint(5, 300),
            "following_count": np.random.randint(200, 5000),
            "posts_count": np.random.randint(0, 10),
            "highlights_count": 0,
            "tagged_posts_count": np.random.randint(0, 3),
            "follower_following_ratio": round(friends / max(np.random.randint(200, 5000), 1), 4),
            "posts_per_follower": round(np.random.randint(0, 5) / max(friends, 1), 6),
            "following_per_follower": round(np.random.randint(200, 5000) / max(friends, 1), 4),
            "avg_likes_per_post": np.random.randint(0, 10),
            "avg_comments_per_post": np.random.randint(0, 3),
            "engagement_rate": round(np.random.uniform(0, 0.005), 6),
            "avg_views_per_reel": np.random.randint(0, 100),
            "account_age_days": np.random.randint(1, 120),
            "days_since_last_post": np.random.randint(60, 700),
            "posts_per_month": round(np.random.uniform(0, 0.5), 3),
            "posting_frequency_score": round(np.random.uniform(0, 0.2), 3),
            "avg_caption_length": np.random.randint(0, 15),
            "avg_hashtag_count": np.random.randint(10, 25),
            "avg_mention_count": np.random.randint(0, 2),
            "uses_generic_captions": np.random.choice([0, 1], p=[0.2, 0.8]),
            "repeated_hashtag_ratio": round(np.random.uniform(0.6, 1.0), 3),
            "mutual_followers_count": np.random.randint(0, 5),
            "blocked_by_count": np.random.randint(3, 50),
            "spam_report_count": np.random.randint(1, 30),
            "similar_accounts_flagged": np.random.randint(0, 8),
            "login_frequency_score": round(np.random.uniform(0.0, 0.4), 3),
            "unusual_login_location": np.random.choice([0, 1], p=[0.2, 0.8]),
            "bot_activity_score": round(np.random.uniform(0.6, 1.0), 3),
            "purchased_followers_score": round(np.random.uniform(0.5, 1.0), 3),
            # Facebook-specific
            "friends_count": friends,
            "groups_joined": np.random.randint(0, 5),
            "pages_liked": np.random.randint(500, 5000),
            "events_attended": 0,
            "check_ins_count": 0,
            "reviews_count": 0,
            "photos_count": np.random.randint(0, 5),
            "videos_count": 0,
            "shares_count": np.random.randint(0, 10),
            "reactions_given": np.random.randint(500, 5000),
            "cover_photo_changes": np.random.randint(0, 2),
            "profile_pic_changes": np.random.randint(2, 8),
            "username_changes": np.random.randint(1, 4),
            "label": 1
        })

    for _ in range(n_real):
        friends = np.random.randint(200, 3000)
        records.append({
            "platform": "facebook",
            "username_length": np.random.randint(5, 20),
            "username_digit_count": np.random.randint(0, 2),
            "username_has_special_char": np.random.choice([0, 1], p=[0.8, 0.2]),
            "full_name_length": np.random.randint(10, 35),
            "full_name_word_count": np.random.randint(2, 4),
            "has_profile_pic": np.random.choice([0, 1], p=[0.05, 0.95]),
            "is_private": np.random.choice([0, 1], p=[0.5, 0.5]),
            "is_verified": np.random.choice([0, 1], p=[0.9, 0.1]),
            "bio_length": np.random.randint(20, 200),
            "bio_word_count": np.random.randint(5, 30),
            "bio_has_url": np.random.choice([0, 1], p=[0.5, 0.5]),
            "bio_has_phone": np.random.choice([0, 1], p=[0.7, 0.3]),
            "bio_has_emoji": np.random.choice([0, 1], p=[0.5, 0.5]),
            "followers_count": np.random.randint(100, 5000),
            "following_count": np.random.randint(100, 1000),
            "posts_count": np.random.randint(50, 2000),
            "highlights_count": 0,
            "tagged_posts_count": np.random.randint(20, 300),
            "follower_following_ratio": round(np.random.randint(100, 5000) / max(np.random.randint(100, 1000), 1), 4),
            "posts_per_follower": round(np.random.randint(50, 2000) / max(friends, 1), 6),
            "following_per_follower": round(np.random.randint(100, 1000) / max(friends, 1), 4),
            "avg_likes_per_post": np.random.randint(20, 500),
            "avg_comments_per_post": np.random.randint(5, 100),
            "engagement_rate": round(np.random.uniform(0.01, 0.08), 6),
            "avg_views_per_reel": np.random.randint(200, 10000),
            "account_age_days": np.random.randint(500, 5000),
            "days_since_last_post": np.random.randint(0, 15),
            "posts_per_month": round(np.random.uniform(3, 30), 3),
            "posting_frequency_score": round(np.random.uniform(0.5, 1.0), 3),
            "avg_caption_length": np.random.randint(30, 400),
            "avg_hashtag_count": np.random.randint(0, 8),
            "avg_mention_count": np.random.randint(0, 5),
            "uses_generic_captions": np.random.choice([0, 1], p=[0.8, 0.2]),
            "repeated_hashtag_ratio": round(np.random.uniform(0.0, 0.3), 3),
            "mutual_followers_count": np.random.randint(50, 500),
            "blocked_by_count": 0,
            "spam_report_count": 0,
            "similar_accounts_flagged": 0,
            "login_frequency_score": round(np.random.uniform(0.6, 1.0), 3),
            "unusual_login_location": np.random.choice([0, 1], p=[0.9, 0.1]),
            "bot_activity_score": round(np.random.uniform(0.0, 0.15), 3),
            "purchased_followers_score": round(np.random.uniform(0.0, 0.15), 3),
            "friends_count": friends,
            "groups_joined": np.random.randint(5, 100),
            "pages_liked": np.random.randint(50, 500),
            "events_attended": np.random.randint(5, 100),
            "check_ins_count": np.random.randint(5, 200),
            "reviews_count": np.random.randint(0, 50),
            "photos_count": np.random.randint(50, 1000),
            "videos_count": np.random.randint(5, 200),
            "shares_count": np.random.randint(10, 300),
            "reactions_given": np.random.randint(50, 2000),
            "cover_photo_changes": np.random.randint(2, 10),
            "profile_pic_changes": np.random.randint(1, 5),
            "username_changes": np.random.randint(0, 1),
            "label": 0
        })

    return records


def generate_youtube(n_fake, n_real):
    records = []

    for _ in range(n_fake):
        subs = np.random.randint(0, 500)
        records.append({
            "platform": "youtube",
            "username_length": np.random.randint(15, 35),
            "username_digit_count": np.random.randint(4, 12),
            "username_has_special_char": np.random.choice([0, 1], p=[0.2, 0.8]),
            "full_name_length": np.random.randint(0, 8),
            "full_name_word_count": np.random.randint(0, 2),
            "has_profile_pic": np.random.choice([0, 1], p=[0.5, 0.5]),
            "is_private": 0,
            "is_verified": 0,
            "bio_length": np.random.randint(0, 30),
            "bio_word_count": np.random.randint(0, 5),
            "bio_has_url": np.random.choice([0, 1], p=[0.5, 0.5]),
            "bio_has_phone": np.random.choice([0, 1], p=[0.7, 0.3]),
            "bio_has_emoji": np.random.choice([0, 1], p=[0.6, 0.4]),
            "followers_count": subs,
            "following_count": 0,
            "posts_count": np.random.randint(0, 5),
            "highlights_count": 0,
            "tagged_posts_count": 0,
            "follower_following_ratio": 0,
            "posts_per_follower": round(np.random.randint(0, 5) / max(subs, 1), 6),
            "following_per_follower": 0,
            "avg_likes_per_post": np.random.randint(0, 10),
            "avg_comments_per_post": np.random.randint(0, 3),
            "engagement_rate": round(np.random.uniform(0, 0.005), 6),
            "avg_views_per_reel": np.random.randint(0, 50),
            "account_age_days": np.random.randint(1, 90),
            "days_since_last_post": np.random.randint(60, 1000),
            "posts_per_month": round(np.random.uniform(0, 0.5), 3),
            "posting_frequency_score": round(np.random.uniform(0, 0.2), 3),
            "avg_caption_length": np.random.randint(0, 20),
            "avg_hashtag_count": np.random.randint(10, 30),
            "avg_mention_count": 0,
            "uses_generic_captions": np.random.choice([0, 1], p=[0.1, 0.9]),
            "repeated_hashtag_ratio": round(np.random.uniform(0.6, 1.0), 3),
            "mutual_followers_count": 0,
            "blocked_by_count": np.random.randint(2, 30),
            "spam_report_count": np.random.randint(0, 20),
            "similar_accounts_flagged": np.random.randint(0, 5),
            "login_frequency_score": round(np.random.uniform(0, 0.3), 3),
            "unusual_login_location": np.random.choice([0, 1], p=[0.3, 0.7]),
            "bot_activity_score": round(np.random.uniform(0.6, 1.0), 3),
            "purchased_followers_score": round(np.random.uniform(0.5, 1.0), 3),
            # YouTube-specific
            "total_views": np.random.randint(0, 1000),
            "video_count": np.random.randint(0, 5),
            "avg_video_duration_sec": np.random.randint(0, 120),
            "avg_video_likes": np.random.randint(0, 20),
            "avg_video_dislikes": np.random.randint(0, 50),
            "avg_video_comments": np.random.randint(0, 5),
            "avg_video_views": np.random.randint(0, 100),
            "playlists_count": 0,
            "community_posts_count": 0,
            "shorts_count": np.random.randint(0, 3),
            "has_channel_art": np.random.choice([0, 1], p=[0.6, 0.4]),
            "channel_keywords_count": np.random.randint(0, 3),
            "about_section_length": np.random.randint(0, 20),
            "label": 1
        })

    for _ in range(n_real):
        subs = np.random.randint(1000, 1000000)
        videos = np.random.randint(20, 500)
        records.append({
            "platform": "youtube",
            "username_length": np.random.randint(4, 20),
            "username_digit_count": np.random.randint(0, 2),
            "username_has_special_char": np.random.choice([0, 1], p=[0.7, 0.3]),
            "full_name_length": np.random.randint(10, 40),
            "full_name_word_count": np.random.randint(2, 5),
            "has_profile_pic": np.random.choice([0, 1], p=[0.03, 0.97]),
            "is_private": 0,
            "is_verified": np.random.choice([0, 1], p=[0.7, 0.3]),
            "bio_length": np.random.randint(50, 300),
            "bio_word_count": np.random.randint(10, 50),
            "bio_has_url": np.random.choice([0, 1], p=[0.2, 0.8]),
            "bio_has_phone": np.random.choice([0, 1], p=[0.8, 0.2]),
            "bio_has_emoji": np.random.choice([0, 1], p=[0.4, 0.6]),
            "followers_count": subs,
            "following_count": 0,
            "posts_count": videos,
            "highlights_count": 0,
            "tagged_posts_count": 0,
            "follower_following_ratio": 0,
            "posts_per_follower": round(videos / max(subs, 1), 8),
            "following_per_follower": 0,
            "avg_likes_per_post": np.random.randint(500, 50000),
            "avg_comments_per_post": np.random.randint(50, 5000),
            "engagement_rate": round(np.random.uniform(0.02, 0.12), 6),
            "avg_views_per_reel": np.random.randint(5000, 500000),
            "account_age_days": np.random.randint(500, 5000),
            "days_since_last_post": np.random.randint(0, 14),
            "posts_per_month": round(np.random.uniform(2, 20), 3),
            "posting_frequency_score": round(np.random.uniform(0.5, 1.0), 3),
            "avg_caption_length": np.random.randint(100, 1000),
            "avg_hashtag_count": np.random.randint(3, 15),
            "avg_mention_count": np.random.randint(0, 5),
            "uses_generic_captions": np.random.choice([0, 1], p=[0.85, 0.15]),
            "repeated_hashtag_ratio": round(np.random.uniform(0.0, 0.3), 3),
            "mutual_followers_count": 0,
            "blocked_by_count": 0,
            "spam_report_count": 0,
            "similar_accounts_flagged": 0,
            "login_frequency_score": round(np.random.uniform(0.6, 1.0), 3),
            "unusual_login_location": np.random.choice([0, 1], p=[0.95, 0.05]),
            "bot_activity_score": round(np.random.uniform(0.0, 0.1), 3),
            "purchased_followers_score": round(np.random.uniform(0.0, 0.1), 3),
            "total_views": np.random.randint(50000, 100000000),
            "video_count": videos,
            "avg_video_duration_sec": np.random.randint(180, 1800),
            "avg_video_likes": np.random.randint(500, 50000),
            "avg_video_dislikes": np.random.randint(10, 1000),
            "avg_video_comments": np.random.randint(50, 5000),
            "avg_video_views": np.random.randint(5000, 500000),
            "playlists_count": np.random.randint(5, 100),
            "community_posts_count": np.random.randint(10, 500),
            "shorts_count": np.random.randint(5, 200),
            "has_channel_art": 1,
            "channel_keywords_count": np.random.randint(5, 30),
            "about_section_length": np.random.randint(100, 500),
            "label": 0
        })

    return records


if __name__ == "__main__":
    all_records = []
    # Instagram: 800 fake, 800 real
    all_records += generate_instagram(800, 800)
    # Facebook: 700 fake, 700 real
    all_records += generate_facebook(700, 700)
    # YouTube: 500 fake, 500 real
    all_records += generate_youtube(500, 500)

    df = pd.DataFrame(all_records)

    # Fill any NaN
    df = df.fillna(0)

    print(f"Total records: {len(df)}")
    print(f"Fake: {df['label'].sum()}, Real: {(df['label']==0).sum()}")
    print(f"Columns: {len(df.columns)}")
    print(df.dtypes)

    os.makedirs("dataset", exist_ok=True)
    df.to_csv("dataset/fake_social_media_accounts.csv", index=False)
    print("Dataset saved to dataset/fake_social_media_accounts.csv")
