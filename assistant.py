"""
=========================================
assistant.py
EVA (Emotion Virtual Assistant)
 AI Voice Assistant
Version 6.7 - Performance Optimized & Threaded
=========================================
"""

import threading
import time
import cv2  # Used for frame downscaling to reduce vision pipeline load
import config

from camera import Camera
from sounddevice import speak, take_command
from emotion import detect_emotion
from mood import analyze_mood, mood_response
from database import create_table, save_mood

try:
    from google import genai
    GENAI_AVAILABLE = True
except ImportError:
    try:
        import google.generativeai as genai
        GENAI_AVAILABLE = True
    except ImportError:
        GENAI_AVAILABLE = False

try:
    from wiki_engine import fetch_wikipedia_summary
    WIKI_AVAILABLE = True
except ImportError:
    WIKI_AVAILABLE = False


class EVA:

    def __init__(self):

        print("=" * 50)
        print("Starting EVA AI Voice Assistant (Optimized)")
        print("=" * 50)

        # ---------------------------------
        # Database
        # ---------------------------------
        create_table()

        # ---------------------------------
        # Camera
        # ---------------------------------
        self.camera = Camera()

        if not self.camera.start():
            raise Exception("Unable to start camera.")

        # ---------------------------------
        # Assistant State
        # ---------------------------------
        self.running = False
        self.started = False

        self.status = "Ready"
        self.ai_status = "Ready"

        # ---------------------------------
        # Camera & Emotion Data
        # ---------------------------------
        self.current_frame = None

        self.current_emotion = "Unknown"
        self.current_mood = "Unknown"

        self.last_emotion = ""
        self.last_detect_time = 0
        self.is_detecting_emotion = False  # Flag to prevent overlapping emotion threads

        # ---------------------------------
        # Voice Flags
        # ---------------------------------
        self.is_listening = False
        self.is_speaking = False

        # ---------------------------------
        # Performance
        # ---------------------------------
        self.fps = 0
        self.last_frame_time = time.time()

        # ---------------------------------
        # AI Engine Initialization
        # ---------------------------------
        self.ai_client = None
        if GENAI_AVAILABLE:
            api_key = getattr(config, "GEMINI_API_KEY", None)
            if api_key:
                try:
                    if hasattr(genai, "Client"):
                        self.ai_client = genai.Client(api_key=api_key)
                    else:
                        genai.configure(api_key=api_key)
                        self.ai_client = genai
                    
                    print("[AI ENGINE] Gemini API Client Initialized successfully.")
                except Exception as e:
                    print(f"[AI ENGINE] Gemini Initialization Error: {e}")

        print("EVA Initialized Successfully")

    # =========================================
    # Siri-like General AI Answer Handler
    # =========================================
    def get_ai_answer(self, query):
        """Generates a concise 1-2 sentence spoken answer using lightweight Gemini models or Wikipedia."""
        self.ai_status = "Thinking..."

        # Fastest lightweight models prioritized to minimize latency
        candidate_models = [
            "gemini-2.0-flash-lite",
            "gemini-2.0-flash",
            "gemini-1.5-flash",
        ]

        if GENAI_AVAILABLE and self.ai_client:
            prompt = (
                "You are EVA, a smart voice assistant like Siri. "
                "Answer the query concisely in 1 or 2 short sentences for spoken text-to-speech output: "
                f"{query}"
            )

            for model_name in candidate_models:
                try:
                    if hasattr(self.ai_client, "models"):
                        response = self.ai_client.models.generate_content(
                            model=model_name,
                            contents=prompt,
                        )
                        if response and response.text:
                            return response.text.strip()

                    elif hasattr(self.ai_client, "GenerativeModel"):
                        model_instance = self.ai_client.GenerativeModel(model_name)
                        response = model_instance.generate_content(prompt)
                        if response and response.text:
                            return response.text.strip()

                except Exception as e:
                    err_msg = str(e)
                    if "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg:
                        print(f"[AI ENGINE] Rate limit hit for '{model_name}'. Switching to fallback...")
                        time.sleep(0.3)
                    else:
                        print(f"[AI ENGINE] Model '{model_name}' unavailable: {err_msg[:60]}...")
                    continue  # Failover to next candidate model

        if WIKI_AVAILABLE:
            try:
                print("[WIKI ENGINE] Fetching Wikipedia fallback response...")
                wiki_response = fetch_wikipedia_summary(query, max_sentences=2)
                if wiki_response and "couldn't find" not in wiki_response.lower():
                    return wiki_response
            except Exception as e:
                print(f"[WIKI ENGINE] Wikipedia Error: {e}")

        return "I'm sorry, I couldn't find an answer to that right now."

    # =========================================
    # Background Thread for Emotion Detection
    # =========================================
    def _run_emotion_detection(self, frame):
        """Runs heavy facial recognition in a non-blocking background thread on a downscaled frame."""
        self.is_detecting_emotion = True
        try:
            # Downscale frame to width 320 to drastically reduce CPU/GPU processing overhead
            h, w = frame.shape[:2]
            target_w = 320
            target_h = int(h * (target_w / w))
            small_frame = cv2.resize(frame, (target_w, target_h), interpolation=cv2.INTER_AREA)

            emotion = detect_emotion(small_frame)
            if not emotion:
                emotion = "Unknown"
        except Exception as e:
            print("Emotion Detection Error:", e)
            emotion = "Unknown"

        mood = analyze_mood(emotion)

        self.current_emotion = emotion
        self.current_mood = mood

        if emotion != self.last_emotion:
            try:
                response = mood_response(mood)
                save_mood(emotion, mood, response)
                print(f"[MOOD UPDATED] Emotion: {emotion} | Mood: {mood}")
            except Exception as e:
                print("Database Error:", e)

            self.last_emotion = emotion

        if not self.is_listening and not self.is_speaking:
            self.ai_status = "Monitoring"

        self.is_detecting_emotion = False

    # =========================================
    # Face & Frame Dispatcher
    # =========================================
    def process_face(self):

        frame = self.camera.get_frame()

        if frame is None:
            return

        self.current_frame = frame

        current_time = time.time()
        dt = current_time - self.last_frame_time

        if dt > 0:
            self.fps = round(1 / dt, 1)

        self.last_frame_time = current_time

        # Throttle emotion detection frequency
        if current_time - self.last_detect_time < config.DETECTION_INTERVAL:
            return

        # Skip if a detection worker thread is already running
        if self.is_detecting_emotion:
            return

        self.last_detect_time = current_time

        if not self.is_listening and not self.is_speaking:
            self.ai_status = "Detecting Emotion..."

        # Offload detection to a background thread to prevent camera/UI stutter
        threading.Thread(
            target=self._run_emotion_detection,
            args=(frame.copy(),),
            daemon=True
        ).start()

    # =========================================
    # Dashboard Data
    # =========================================
    def get_dashboard_data(self):
        return {
            "emotion": self.current_emotion,
            "mood": self.current_mood,
            "fps": self.fps,
            "status": self.status,
            "ai_status": self.ai_status,
        }

    # =========================================
    # Voice Processing & Siri-Style Logic
    # =========================================
    def process_voice(self):

        self.status = "Listening"
        self.ai_status = "Listening..."
        self.is_listening = True

        command = ""
        try:
            command = take_command()
        except Exception as e:
            print("Voice Error:", e)

        self.is_listening = False

        if not command or not command.strip():
            self.status = "Running"
            self.ai_status = "Monitoring"
            return

        command = command.lower().strip()
        print(f"User : {command}")

        self.status = "Speaking"
        self.ai_status = "Speaking..."
        self.is_speaking = True

        # -------------------------------------
        # System Commands
        # -------------------------------------
        if any(word in command for word in config.EXIT_COMMANDS):
            speak("Goodbye! Have a nice day.")
            self.stop()
            return

        elif "hello" in command or "hi" in command:
            response = f"Hello {config.USER_NAME}. How can I help you today?"

        elif "time" in command:
            current_time = time.strftime("%I:%M %p")
            response = f"The current time is {current_time}."

        elif "date" in command:
            current_date = time.strftime("%A, %d %B %Y")
            response = f"Today is {current_date}."

        elif "emotion" in command:
            response = f"Your current emotion is {self.current_emotion}."

        elif "mood" in command:
            response = f"Your current mood is {self.current_mood}."

        elif "camera" in command:
            response = "Camera is working properly."

        elif "your name" in command:
            response = f"My name is {config.ASSISTANT_NAME}."

        elif "my name" in command:
            response = f"Your name is {config.USER_NAME}."

        elif "status" in command:
            response = f"My current status is {self.ai_status}."

        # -------------------------------------
        # General AI Siri Q&A Fallback
        # -------------------------------------
        else:
            response = self.get_ai_answer(command)

        speak(response)

        self.is_speaking = False
        self.status = "Running"
        self.ai_status = "Monitoring"

    # =========================================
    # Listen Thread Launcher
    # =========================================
    def listen(self):
        if self.is_listening or self.is_speaking:
            return

        threading.Thread(target=self.process_voice, daemon=True).start()

    # =========================================
    # Main Loop
    # =========================================
    def run(self):

        self.running = True
        self.status = "Running"
        self.ai_status = "Monitoring"

        if not self.started:
            speak(f"Hello! I am {config.ASSISTANT_NAME}. How can I help you today?")
            self.started = True

        print("EVA Assistant Started")

        while self.running:
            try:
                self.process_face()
                # Reduced loop frequency to ~10 FPS (0.1s) to eliminate high CPU usage
                time.sleep(0.1)
            except Exception as e:
                print("Main Loop Error:", e)
                time.sleep(0.1)

        print("EVA Main Loop Stopped")

    # =========================================
    # Stop Assistant
    # =========================================
    def stop(self):

        if not self.running:
            return

        print("Stopping EVA Assistant...")

        self.running = False
        self.status = "Stopped"
        self.ai_status = "Offline"

        self.is_listening = False
        self.is_speaking = False

        try:
            if self.camera:
                self.camera.stop()
        except Exception as e:
            print("Camera Stop Error:", e)

        self.current_frame = None
        print("Assistant Stopped Successfully")

    # =========================================
    # Getters
    # =========================================
    def get_frame(self):
        return self.current_frame

    def get_emotion(self):
        return self.current_emotion

    def get_mood(self):
        return self.current_mood

    def get_status(self):
        return self.status

    def get_ai_status(self):
        return self.ai_status

    def get_fps(self):
        return self.fps

    def listening(self):
        return self.is_listening

    def speaking(self):
        return self.is_speaking

    def is_running(self):
        return self.running

    def get_system_info(self):
        return {
            "camera": self.camera is not None,
            "fps": self.fps,
            "emotion": self.current_emotion,
            "mood": self.current_mood,
            "status": self.status,
            "ai_status": self.ai_status,
            "listening": self.is_listening,
            "speaking": self.is_speaking,
        }


# =========================================
# Execution Entry Point
# =========================================
if __name__ == "__main__":

    eva = EVA()

    try:
        eva.run()
    except KeyboardInterrupt:
        eva.stop()