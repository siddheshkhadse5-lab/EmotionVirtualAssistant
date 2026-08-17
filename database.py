"""
=========================================
database.py
Mood Database Module
AI Voice Assistant Project
=========================================
"""

import sqlite3
import os
from datetime import datetime
import config

# =========================================
# Create Database Connection
# =========================================

def connect_database():
    try:
        os.makedirs(config.DATABASE_FOLDER, exist_ok=True)

        connection = sqlite3.connect(config.DATABASE_PATH)

        return connection

    except Exception as e:
        print("Database Connection Error:", e)
        return None


# =========================================
# Create Mood Table
# =========================================

def create_table():

    conn = connect_database()

    if conn is None:
        return

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mood_history
        (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            emotion TEXT NOT NULL,

            mood TEXT NOT NULL,

            message TEXT,

            date_time TEXT
        )
    """)

    conn.commit()
    conn.close()

    print("Database table ready.")


# =========================================
# Save Mood Data
# =========================================

def save_mood(emotion, mood, message):

    conn = connect_database()

    if conn is None:
        return

    cursor = conn.cursor()

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO mood_history
        (
            emotion,
            mood,
            message,
            date_time
        )

        VALUES (?, ?, ?, ?)
    """,
    (
        emotion,
        mood,
        message,
        current_time
    ))

    conn.commit()
    conn.close()

    print("Mood saved successfully.")


# =========================================
# Get All History
# =========================================

def get_history():

    conn = connect_database()

    if conn is None:
        return []

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM mood_history
        ORDER BY id DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data


# =========================================
# Get Latest Record
# =========================================

def get_last_record():

    conn = connect_database()

    if conn is None:
        return None

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM mood_history
        ORDER BY id DESC
        LIMIT 1
    """)

    record = cursor.fetchone()

    conn.close()

    return record


# =========================================
# Delete All History
# =========================================

def delete_history():

    conn = connect_database()

    if conn is None:
        return

    cursor = conn.cursor()

    cursor.execute("DELETE FROM mood_history")

    conn.commit()

    conn.close()

    print("Database history cleared.")


# =========================================
# Search By Emotion
# =========================================

def search_emotion(emotion):

    conn = connect_database()

    if conn is None:
        return []

    cursor = conn.cursor()

    cursor.execute("""

        SELECT *

        FROM mood_history

        WHERE emotion=?

        ORDER BY id DESC

    """, (emotion,))

    data = cursor.fetchall()

    conn.close()

    return data


# =========================================
# Count Total Records
# =========================================

def total_records():

    conn = connect_database()

    if conn is None:
        return 0

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM mood_history")

    total = cursor.fetchone()[0]

    conn.close()

    return total


# =========================================
# Testing
# =========================================

if __name__ == "__main__":

    create_table()

    save_mood(
        "happy",
        "Excellent",
        "You look happy. Keep smiling!"
    )

    print("\nLatest Record:")
    print(get_last_record())

    print("\nTotal Records:")
    print(total_records())

    print("\nHistory:")

    history = get_history()

    for record in history:
        print(record)