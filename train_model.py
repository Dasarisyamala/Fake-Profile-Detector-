import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import pickle
import os

np.random.seed(42)

# Cap the follower/following ratio to avoid extreme outliers skewing the model.
MAX_FOLLOWER_RATIO = 100

def generate_real_profiles(n=1000):
    data = []
    for _ in range(n):
        followers = np.random.randint(100, 5000)
        following = np.random.randint(50, 2000)
        posts = np.random.randint(5, 500)
        has_pic = np.random.choice([0, 1], p=[0.05, 0.95])
        is_private = np.random.choice([0, 1], p=[0.4, 0.6])
        username_len = np.random.randint(4, 20)
        digit_count = np.random.randint(0, 3)
        bio_len = np.random.randint(20, 150)
        ratio = min(followers / max(following, 1), MAX_FOLLOWER_RATIO)
        data.append([followers, following, posts, has_pic, is_private,
                     username_len, digit_count, bio_len, ratio, 0])
    return data

def generate_fake_profiles(n=1000):
    data = []
    for _ in range(n):
        followers = np.random.randint(5, 200)
        following = np.random.randint(500, 5000)
        posts = np.random.randint(0, 20)
        has_pic = np.random.choice([0, 1], p=[0.7, 0.3])
        is_private = np.random.choice([0, 1], p=[0.8, 0.2])
        username_len = np.random.randint(10, 30)
        digit_count = np.random.randint(3, 15)
        bio_len = np.random.randint(0, 30)
        ratio = min(followers / max(following, 1), MAX_FOLLOWER_RATIO)
        data.append([followers, following, posts, has_pic, is_private,
                     username_len, digit_count, bio_len, ratio, 1])
    return data

columns = ['follower_count', 'following_count', 'post_count', 'has_profile_pic',
           'is_private', 'username_length', 'username_digit_count', 'bio_length',
           'follower_following_ratio', 'is_fake']

real = generate_real_profiles(1000)
fake = generate_fake_profiles(1000)
df = pd.DataFrame(real + fake, columns=columns)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

features = ['follower_count', 'following_count', 'post_count', 'has_profile_pic',
            'is_private', 'username_length', 'username_digit_count', 'bio_length',
            'follower_following_ratio']
X = df[features]
y = df['is_fake']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train_scaled, y_train)

y_pred = model.predict(X_test_scaled)
accuracy = accuracy_score(y_test, y_pred)
print(f"Model Accuracy: {accuracy:.4f}")

os.makedirs('model', exist_ok=True)
with open('model/fake_detector.pkl', 'wb') as f:
    pickle.dump(model, f)
with open('model/scaler.pkl', 'wb') as f:
    pickle.dump(scaler, f)
print("Model saved to model/fake_detector.pkl")
print("Scaler saved to model/scaler.pkl")
