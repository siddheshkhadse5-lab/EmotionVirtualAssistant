"""
=========================================
mood.py
Mood Analysis Module
AI Voice Assistant Project
=========================================
"""

import config


# =========================================
# Convert Emotion To Mood
# =========================================

def analyze_mood(emotion):

    emotion = emotion.lower()


    if emotion in config.MOOD_MAP:

        mood = config.MOOD_MAP[emotion]

    else:

        mood = "Normal"


    return mood



# =========================================
# Generate Response
# =========================================

def mood_response(mood):


    responses = {


        "Excellent":
            "You look happy. Keep smiling!",


        "Normal":
            "You look calm and normal.",


        "Low":
            "You seem sad. I hope you feel better soon.",


        "Stressed":
            "You seem stressed. Try to relax.",


        "Anxious":
            "You look anxious. Take a deep breath.",


        "Excited":
            "You look excited today!",


        "Uncomfortable":
            "You don't seem comfortable."

    }


    return responses.get(
        mood,
        "Have a nice day."
    )



# =========================================
# Testing
# =========================================

if __name__ == "__main__":


    test_emotions = [

        "happy",
        "sad",
        "angry",
        "neutral",
        "fear"

    ]


    for emotion in test_emotions:


        mood = analyze_mood(
            emotion
        )


        response = mood_response(
            mood
        )


        print(
            "Emotion:",
            emotion
        )

        print(
            "Mood:",
            mood
        )

        print(
            "EVA:",
            response
        )

        print("----------------")