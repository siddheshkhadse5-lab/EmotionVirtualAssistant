"""
=========================================
sounddevice.py
Reliable Siri-Style Speech & Voice Input
=========================================
"""

import pyttsx3
import speech_recognition as sr
import config

_speaking = False
_listening = False


def is_speaking():
    return _speaking


def is_listening():
    return _listening


def speak(text):
    """Direct, synchronous TTS speech output."""
    global _speaking
    if not text or not str(text).strip():
        return

    _speaking = True
    print("EVA Speaking :", text)

    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", getattr(config, "VOICE_RATE", 170))
        engine.setProperty("volume", getattr(config, "VOICE_VOLUME", 1.0))

        voices = engine.getProperty("voices")
        for voice in voices:
            if "zira" in voice.name.lower() or "female" in voice.name.lower():
                engine.setProperty("voice", voice.id)
                break

        engine.say(str(text))
        engine.runAndWait()
        engine.stop()
    except Exception as e:
        print("TTS Audio Output Error:", e)
    finally:
        _speaking = False


def take_command():
    """Captures microphone input reliably."""
    global _listening

    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.7

    try:
        _listening = True

        with sr.Microphone() as source:
            print("Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=0.3)

            audio = recognizer.listen(
                source,
                timeout=4,
                phrase_time_limit=6
            )

        print("Recognizing...")
        command = recognizer.recognize_google(audio)
        command = command.lower().strip()

        print("User :", command)
        return command

    except (sr.WaitTimeoutError, sr.UnknownValueError):
        pass
    except Exception as e:
        print("Voice Error:", e)
    finally:
        _listening = False

    return ""