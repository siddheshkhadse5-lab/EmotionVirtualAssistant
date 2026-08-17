"""
=========================================
config.py
EVA AI Voice Assistant Configuration
Version 6.3
=========================================
"""

import os

# =========================================
# Project Information
# =========================================

PROJECT_NAME = "EVA AI Voice Assistant"
VERSION = "6.3"

ASSISTANT_NAME = "EVA"
USER_NAME = "User"

# =========================================
# Base Directory
# =========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# =========================================
# Window Configuration (Adjusted for Layout)
# =========================================

WINDOW_TITLE = "EVA - AI Voice Assistant"

WINDOW_WIDTH = 1150
WINDOW_HEIGHT = 760

# =========================================
# Camera Display Configuration
# =========================================

CAMERA_ID = 0

CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480

CAMERA_FPS = 30

# =========================================
# Voice Engine Parameters
# =========================================

VOICE_RATE = 170
VOICE_VOLUME = 1.0

# =========================================
# Detection Parameters
# =========================================

DETECTION_INTERVAL = 3

# =========================================
# Folder Paths
# =========================================

DATABASE_FOLDER = os.path.join(BASE_DIR, "database")
MODEL_FOLDER = os.path.join(BASE_DIR, "models")
IMAGE_FOLDER = os.path.join(BASE_DIR, "images")
EMOTION_IMAGE_FOLDER = os.path.join(IMAGE_FOLDER, "emotions")
MUSIC_FOLDER = os.path.join(BASE_DIR, "music")

# =========================================
# Database
# =========================================

DATABASE_PATH = os.path.join(DATABASE_FOLDER, "mood.db")

# =========================================
# Machine Learning Models
# =========================================

EMOTION_MODEL = os.path.join(MODEL_FOLDER, "emotion_model.h5")
CASCADE_PATH = os.path.join(MODEL_FOLDER, "haarcascade_frontalface_default.xml")

# =========================================
# Application Logos
# =========================================

LOGO_PATH = os.path.join(IMAGE_FOLDER, "logo.png")

# =========================================
# Emotion Images Dictionary
# =========================================

EMOTION_IMAGES = {
    "happy": os.path.join(EMOTION_IMAGE_FOLDER, "happy.png"),
    "sad": os.path.join(EMOTION_IMAGE_FOLDER, "sad.png"),
    "angry": os.path.join(EMOTION_IMAGE_FOLDER, "angry.png"),
    "neutral": os.path.join(EMOTION_IMAGE_FOLDER, "neutral.png"),
    "fear": os.path.join(EMOTION_IMAGE_FOLDER, "fear.png"),
    "surprise": os.path.join(EMOTION_IMAGE_FOLDER, "surprise.png"),
    "disgust": os.path.join(EMOTION_IMAGE_FOLDER, "disgust.png"),
    "unknown": os.path.join(EMOTION_IMAGE_FOLDER, "unknown.png"),
}

# =========================================
# Music Folder Directory
# =========================================

MUSIC_DIR = MUSIC_FOLDER

# =========================================
# API Credentials
# =========================================

GEMINI_API_KEY = "AQ.Ab8RN6KpqdyM3BiOWTL8bpNmZcUROx5v2NMiKCFpoOepfarCBQ"
OPENAI_API_KEY = ""
WEATHER_API_KEY = ""

# =========================================
# Voice Control Commands
# =========================================

EXIT_COMMANDS = [
    "exit",
    "quit",
    "close",
    "stop",
    "bye",
    "goodbye",
]

# =========================================
# Supported Emotions List
# =========================================

EMOTIONS = [
    "happy",
    "sad",
    "angry",
    "neutral",
    "fear",
    "surprise",
    "disgust",
    "unknown",
]

# =========================================
# Mood Mapping Table
# =========================================

MOOD_MAP = {
    "happy": "Excellent",
    "neutral": "Normal",
    "sad": "Low",
    "angry": "Stressed",
    "fear": "Anxious",
    "surprise": "Excited",
    "disgust": "Uncomfortable",
    "unknown": "Unknown",
}

# =========================================
# Ensure System Directories Exist
# =========================================

for folder in [
    DATABASE_FOLDER,
    MODEL_FOLDER,
    IMAGE_FOLDER,
    EMOTION_IMAGE_FOLDER,
    MUSIC_FOLDER,
]:
    os.makedirs(folder, exist_ok=True)

# =========================================
# Verify Critical Assets
# =========================================


def check_file(path, name):
    if os.path.exists(path):
        print(f"[OK] {name}")
        return True
    print(f"[WARNING] Missing: {name}")
    return False


print("--- Checking Critical System Files ---")
check_file(EMOTION_MODEL, "emotion_model.h5")
check_file(CASCADE_PATH, "haarcascade_frontalface_default.xml")
check_file(LOGO_PATH, "logo.png")

print("\n--- Checking Emotion Assets ---")
for emotion, path in EMOTION_IMAGES.items():
    if os.path.exists(path):
        print(f"  ✓ {emotion}.png")
    else:
        print(f"  ✗ {emotion}.png missing")

print("\n[INFO] Configuration v6.3 Loaded Successfully.")