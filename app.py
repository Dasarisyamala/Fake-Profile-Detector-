from flask import Flask, render_template, request, jsonify
import pickle
import numpy as np
import pandas as pd
import os

app = Flask(__name__)

MODEL_PATH = 'model/fake_detector.pkl'
SCALER_PATH = 'model/scaler.pkl'
# Must match the cap used during training in train_model.py
MAX_FOLLOWER_RATIO = 100

model = None
scaler = None

def load_model():
    global model, scaler
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        with open(MODEL_PATH, 'rb') as f:
            model = pickle.load(f)
        with open(SCALER_PATH, 'rb') as f:
            scaler = pickle.load(f)
        return True
    return False

load_model()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if model is None or scaler is None:
        return render_template('index.html', error="Model not found. Please run train_model.py first.")

    username = request.form.get('username', '').strip().lstrip('@')
    use_manual = request.form.get('use_manual', 'false') == 'true'

    profile_data = {}
    error_message = None

    if username and not use_manual:
        try:
            import instaloader
            L = instaloader.Instaloader()
            profile = instaloader.Profile.from_username(L.context, username)

            followers = profile.followers
            following = profile.followees
            posts = profile.mediacount
            # Heuristic: Instagram's default avatar URLs contain 'avatar' or '44884218_373949863';
            # this may need updating if Instagram changes their CDN URL patterns.
            has_pic = 1 if (profile.profile_pic_url and 'avatar' not in profile.profile_pic_url) else 0
            is_private = 1 if profile.is_private else 0
            bio = profile.biography or ''
            bio_length = len(bio)
            username_length = len(profile.username)
            digit_count = sum(c.isdigit() for c in profile.username)

            profile_data = {
                'username': profile.username,
                'full_name': profile.full_name,
                'bio': bio,
                'followers': followers,
                'following': following,
                'posts': posts,
                'is_private': is_private,
                'has_profile_pic': has_pic,
            }
        except Exception as e:
            error_message = f"Could not fetch profile '{username}': {str(e)}. Please use manual input."
            return render_template('index.html', error=error_message)
    else:
        try:
            followers = int(request.form.get('manual_followers', 0))
            following = int(request.form.get('manual_following', 0))
            posts = int(request.form.get('manual_posts', 0))
            has_pic = 1 if request.form.get('manual_has_pic') == 'on' else 0
            is_private = 1 if request.form.get('manual_is_private') == 'on' else 0
            username_length = int(request.form.get('manual_username_length', 10))
            digit_count = int(request.form.get('manual_digit_count', 0))
            bio_length = int(request.form.get('manual_bio_length', 0))
            display_username = username if username else 'manual_input'

            profile_data = {
                'username': display_username,
                'full_name': 'N/A',
                'bio': '',
                'followers': followers,
                'following': following,
                'posts': posts,
                'is_private': is_private,
                'has_profile_pic': has_pic,
            }
        except (ValueError, TypeError) as e:
            return render_template('index.html', error=f"Invalid input: {str(e)}")

    ratio = min(followers / max(following, 1), MAX_FOLLOWER_RATIO)
    feature_columns = [
        'follower_count', 'following_count', 'post_count', 'has_profile_pic',
        'is_private', 'username_length', 'username_digit_count', 'bio_length',
        'follower_following_ratio'
    ]
    features = pd.DataFrame([[
        followers, following, posts, has_pic, is_private,
        username_length, digit_count, bio_length, ratio
    ]], columns=feature_columns)

    features_scaled = scaler.transform(features)
    prediction = model.predict(features_scaled)[0]
    probabilities = model.predict_proba(features_scaled)[0]
    fake_probability = float(probabilities[1])
    trust_score = round((1 - fake_probability) * 100, 1)

    return render_template('result.html',
        username=profile_data.get('username', 'Unknown'),
        followers=followers,
        following=following,
        posts=posts,
        is_fake=bool(prediction),
        fake_probability=round(fake_probability * 100, 1),
        trust_score=trust_score,
        profile_data=profile_data
    )

if __name__ == '__main__':
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug)
