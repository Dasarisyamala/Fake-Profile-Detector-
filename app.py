import os
import pickle

import pandas as pd
from flask import Flask, render_template, request
from sklearn.ensemble import RandomForestClassifier

from instagram_data import get_profile
from train_model import load_available_datasets

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")


def _load_or_train_model():
    """Load model.pkl if it exists and is compatible, otherwise retrain."""
    try:
        with open(MODEL_PATH, "rb") as f:
            return pickle.load(f)
    except Exception:
        pass

    # Train a fresh model from all available datasets
    df, _ = load_available_datasets()
    X = df[["followers", "following", "posts"]]
    y = df["label"]
    m = RandomForestClassifier(n_estimators=100, random_state=42)
    m.fit(X, y)

    # Try to save (will fail on read-only FS like Vercel, that's fine)
    try:
        with open(MODEL_PATH, "wb") as f:
            pickle.dump(m, f)
    except OSError:
        pass

    return m


model = _load_or_train_model()


def _analyze(username, followers, following, posts, bio, profile_pic):
    """Run the ML model and return template variables."""
    features = pd.DataFrame(
        [[followers, following, posts]],
        columns=["followers", "following", "posts"],
    )
    prediction = model.predict(features)
    prob = model.predict_proba(features)
    fake_prob = round(prob[0][1] * 100, 2)
    trust_score = int(100 - fake_prob)

    behavior_score = round((following / (followers + 1)) * 10, 2)
    fake_follower_ratio = round(fake_prob / 100, 2)

    if prediction[0] == 1:
        result = "Fake / Bot Account Detected"
        result_type = "fake"
    else:
        result = "Genuine Profile"
        result_type = "genuine"

    return dict(
        prediction_text=result,
        result_type=result_type,
        probability=fake_prob,
        score=trust_score,
        username=username,
        followers=followers,
        following=following,
        posts=posts,
        bio=bio,
        profile_pic=profile_pic,
        behavior_score=behavior_score,
        fake_ratio=fake_follower_ratio,
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    mode = request.form.get("mode")
    if not mode:
        mode = "instagram" if request.form.get("username") else "manual"

    if mode == "instagram":
        username = request.form.get("username", "").strip()
        if not username:
            return render_template("index.html", error="Please enter a username.")

        data = get_profile(username)
        if "error" in data:
            return render_template("index.html", error=data["error"])

        result = _analyze(
            data["username"],
            data["followers"],
            data["following"],
            data["posts"],
            data["bio"],
            data["profile_pic"],
        )
    else:
        username = request.form.get("manual_username", "").strip() or "user"
        try:
            followers = int(request.form.get("followers", 0))
            following = int(request.form.get("following", 0))
            posts = int(request.form.get("posts", 0))
        except ValueError:
            return render_template(
                "index.html", error="Followers, following, and posts must be numbers."
            )

        bio = request.form.get("bio", "").strip() or "No bio provided"
        profile_pic = ""

        result = _analyze(username, followers, following, posts, bio, profile_pic)
        result["mode"] = "manual"

    return render_template("index.html", **result)


if __name__ == "__main__":
    app.run(debug=True)