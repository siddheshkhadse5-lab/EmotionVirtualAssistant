"""
=========================================
emotion.py
Face Emotion Detection Module with Bounding Overlay
EVA AI Voice Assistant
Version 6.4
=========================================
"""

import os

# Bypass Protobuf/TensorFlow version runtime checks
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"

import cv2
from deepface import DeepFace
import config


# ==========================================
# Core Drawing Helper (Blue Box + Red Banner)
# ==========================================

def draw_face_overlay(frame, region, emotion, score=None):
    """Draws blue face box, red top label, and filled red bottom banner."""
    if frame is None or not region:
        return frame

    x = region.get("x", 0)
    y = region.get("y", 0)
    w = region.get("w", 0)
    h = region.get("h", 0)

    if w <= 0 or h <= 0:
        return frame
    cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)

    top_label = emotion.lower()
    if score is not None:
        top_label += f" ({score:.0f}%)"

    cv2.putText(
        frame,
        top_label,
        (x, max(18, y - 8)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (0, 0, 255),
        2
    )

    banner_height = 32
    cv2.rectangle(
        frame,
        (x, y + h),
        (x + w, y + h + banner_height),
        (0, 0, 255),
        -1
    )

    text_size = cv2.getTextSize(
        emotion.lower(),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        2
    )[0]

    text_x = x + (w - text_size[0]) // 2
    text_y = y + h + 23

    cv2.putText(
        frame,
        emotion.lower(),
        (text_x, text_y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    return frame


# ==========================================
# Detect Emotion
# ==========================================

def detect_emotion(frame):
    if frame is None:
        return "unknown"

    try:
        result = DeepFace.analyze(
            img_path=frame,
            actions=["emotion"],
            detector_backend="opencv",
            enforce_detection=False,
            silent=True
        )

        if isinstance(result, list):
            result = result[0]

        emotion = result.get("dominant_emotion", "unknown").lower()

        if emotion not in config.EMOTIONS:
            emotion = "unknown"

        return emotion

    except Exception as e:
        print("Emotion Detection Error:", e)
        return "unknown"


# ==========================================
# Detect Emotion + Score + Region
# ==========================================

def detect_emotion_full(frame):
    """Returns emotion, confidence score, and face region dict."""
    if frame is None:
        return "unknown", 0, None

    try:
        result = DeepFace.analyze(
            img_path=frame,
            actions=["emotion"],
            detector_backend="opencv",
            enforce_detection=False,
            silent=True
        )

        if isinstance(result, list):
            result = result[0]

        emotion = result.get("dominant_emotion", "unknown").lower()
        score = result.get("emotion", {}).get(emotion, 0)
        region = result.get("region", None)

        if emotion not in config.EMOTIONS:
            emotion = "unknown"

        return emotion, round(score, 1), region

    except Exception:
        return "unknown", 0, None


def detect_emotion_with_score(frame):
    emotion, score, _ = detect_emotion_full(frame)
    return emotion, score


# ==========================================
# Display Emotion (Draw Function)
# ==========================================

def display_emotion(frame, emotion, confidence=None, region=None):
    if frame is None:
        return None

    # If facial region coordinates are available, draw bounding overlay
    if region and region.get("w", 0) > 0:
        return draw_face_overlay(frame, region, emotion, confidence)

    # Fallback top-left HUD banner
    text = f"Emotion : {emotion.title()}"
    if confidence is not None:
        text += f" ({confidence:.1f}%)"

    cv2.rectangle(frame, (10, 10), (360, 55), (40, 40, 40), -1)
    cv2.putText(
        frame,
        text,
        (20, 42),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    return frame


# ==========================================
# Test Entry Point
# ==========================================

if __name__ == "__main__":

    camera = cv2.VideoCapture(config.CAMERA_ID)

    while True:

        ret, frame = camera.read()

        if not ret:
            break

        frame = cv2.flip(frame, 1)

        emotion, score, region = detect_emotion_full(frame)

        frame = display_emotion(
            frame,
            emotion,
            score,
            region
        )

        cv2.imshow("EVA Emotion Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()