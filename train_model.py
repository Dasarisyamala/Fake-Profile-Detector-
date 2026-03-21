import os
import pickle

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REQUIRED_COLUMNS = ["followers", "following", "posts", "label"]
DATASET_CANDIDATES = [
    os.path.join(BASE_DIR, "dataset.csv"),
    os.path.join(BASE_DIR, "datasets", "base_profiles.csv"),
    os.path.join(BASE_DIR, "datasets", "augmented_profiles.csv"),
    os.path.join(BASE_DIR, "datasets", "instagram_collected.csv"),
]


def load_available_datasets(paths=None):
    """Load and merge all available dataset files with the expected schema."""
    candidates = paths or DATASET_CANDIDATES
    frames = []
    used_files = []

    for path in candidates:
        if not os.path.exists(path):
            continue

        df = pd.read_csv(path)
        missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
        if missing:
            raise ValueError(
                f"Dataset '{os.path.basename(path)}' is missing columns: {missing}"
            )

        frames.append(df[REQUIRED_COLUMNS].copy())
        used_files.append(path)

    if not frames:
        raise FileNotFoundError("No dataset files found for training.")

    merged = pd.concat(frames, ignore_index=True)
    merged = merged.dropna().drop_duplicates().reset_index(drop=True)
    return merged, used_files


def train_and_save_model():
    df, used_files = load_available_datasets()
    print("Training with datasets:")
    for path in used_files:
        print(f"- {os.path.relpath(path, BASE_DIR)}")
    print(f"Total rows after cleanup: {len(df)}")

    X = df[["followers", "following", "posts"]]
    y = df["label"].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    model = RandomForestClassifier(n_estimators=200, random_state=42)
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)

    print(f"Model Accuracy: {accuracy:.2%}")
    print("\nClassification Report:")
    print(classification_report(y_test, predictions, target_names=["Genuine", "Fake"]))

    with open(os.path.join(BASE_DIR, "model.pkl"), "wb") as f:
        pickle.dump(model, f)

    print("Model saved as model.pkl")


if __name__ == "__main__":
    train_and_save_model()
