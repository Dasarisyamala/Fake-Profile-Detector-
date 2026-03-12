# Fake Profile Detector 📸

An AI-powered system that analyzes Instagram profile metadata to identify potentially fake or bot accounts, generating a trust score and fake probability using machine learning.

## Features

- **Automated Instagram profile analysis** via username input (using Instaloader)
- **Manual input mode** for analyzing profiles by entering stats directly
- **Machine learning detection** with a RandomForest classifier
- **Trust score & fake probability** generation
- **Visual dashboard** with Chart.js charts (doughnut + bar)
- **Responsive dark UI** with Instagram-inspired gradient design

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Flask |
| Machine Learning | Scikit-learn (RandomForestClassifier) |
| Data Processing | Pandas, NumPy |
| Frontend | HTML5, CSS3, JavaScript |
| Data Extraction | Instaloader |
| Visualization | Chart.js |

## Project Structure

```
Fake-Profile-Detector-/
├── app.py               # Flask application (routes, prediction logic)
├── train_model.py       # ML model training script
├── requirements.txt     # Python dependencies
├── model/
│   ├── fake_detector.pkl  # Trained RandomForest model
│   └── scaler.pkl         # StandardScaler for feature normalization
├── templates/
│   ├── index.html       # Home page (username search + manual input tabs)
│   └── result.html      # Results dashboard with charts
└── static/
    ├── css/style.css    # Dark Instagram-themed styles
    └── js/main.js       # Tab switching, Chart.js initialization
```

## Setup & Installation

```bash
# 1. Clone the repository
git clone https://github.com/Dasarisyamala/Fake-Profile-Detector-.git
cd Fake-Profile-Detector-

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) Retrain the model
python train_model.py

# 5. Run the application
python app.py
```

Open your browser at `http://127.0.0.1:5000`.

## How It Works

### ML Model Features (9 total)

| Feature | Description |
|---|---|
| `follower_count` | Number of followers |
| `following_count` | Number of accounts followed |
| `post_count` | Total posts published |
| `has_profile_pic` | Whether the account has a profile picture |
| `is_private` | Whether the account is private |
| `username_length` | Character length of the username |
| `username_digit_count` | Number of digits in the username |
| `bio_length` | Character length of the biography |
| `follower_following_ratio` | Followers ÷ Following (capped at 100) |

### Fake Profile Indicators

- Very high following count with few followers
- No profile picture
- Very few posts
- Empty biography
- Long username with many digits
- Very low follower/following ratio

## Usage

### Option 1: Search by Username
Enter an Instagram username. The app fetches the profile via Instaloader and runs the ML prediction automatically.

> **Note:** Instagram may rate-limit or block automated requests. If this happens, use Manual Input.

### Option 2: Manual Input
Enter the profile stats directly using the form fields and sliders, then click **Analyze Profile**.

## Screenshots

### Home Page
![Home Page](https://github.com/user-attachments/assets/d404bb87-6a28-42b9-8b1a-23554e3feee0)

### Manual Input Tab
![Manual Input](https://github.com/user-attachments/assets/5f91e904-1858-4b72-ad28-d139fa1f318f)

### Results Dashboard
![Results Dashboard](https://github.com/user-attachments/assets/552ae626-6eba-444d-8512-eb80f728f72a)
