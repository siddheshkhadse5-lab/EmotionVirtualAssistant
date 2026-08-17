"""
=========================================
app.py
EVA Application Controller
=========================================
"""

import time
import threading
import tkinter as tk

import config
from assistant import EVA
from gui.camera_panel import CameraPanel
from gui.header import Header
from gui.sidebar import Sidebar


class EVA_GUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(getattr(config, "WINDOW_TITLE", "EVA - AI Assistant"))

        window_w = getattr(config, "WINDOW_WIDTH", 1150)
        window_h = getattr(config, "WINDOW_HEIGHT", 760)
        self.root.geometry(f"{window_w}x{window_h}")
        self.root.configure(bg="#070A13")
        self.root.resizable(False, False)

        self.assistant = None
        self.assistant_thread = None
        
        self.last_captured_emotion = None
        self.last_auto_time = 0

        self.create_widgets()

        self.root.protocol("WM_DELETE_WINDOW", self.exit_program)
        self.root.after(100, self.update_gui)

    def create_widgets(self):
        self.header = Header(self.root)
        self.header.frame.pack(fill="x", side="top")

        main_container = tk.Frame(self.root, bg="#070A13")
        main_container.pack(fill="both", expand=True, padx=12, pady=10)

        self.sidebar = Sidebar(
            main_container,
            on_start=self.start_assistant,
            on_listen=self.listen,
            on_capture=self.manual_capture_photo,
            on_stop=self.stop_assistant,
            on_exit=self.exit_program,
        )
        self.sidebar.frame.pack(side="left", fill="y", padx=(0, 10))

        right_container = tk.Frame(main_container, bg="#070A13")
        right_container.pack(side="right", fill="both", expand=True)

        self.camera = CameraPanel(right_container)
        self.camera.frame.pack(fill="both", expand=True)

    def safe_update_status(self, status):
        """Thread-safe UI update wrapper for background workers."""
        self.root.after(0, lambda: self.sidebar.update_status(status))

    def start_assistant(self):
        if self.assistant is not None:
            self.sidebar.update_status("RUNNING")
            return

        try:
            self.assistant = EVA()
            self.assistant_thread = threading.Thread(
                target=self.assistant_worker, daemon=True
            )
            self.assistant_thread.start()
            self.sidebar.update_status("STARTED")

        except Exception as e:
            print("Start Error:", e)
            self.sidebar.update_status("ERROR")

    def assistant_worker(self):
        try:
            self.assistant.run()
        except Exception as e:
            print("Assistant Error:", e)
            self.safe_update_status("ERROR")

    def listen(self):
        if self.assistant is None:
            self.sidebar.update_status("START EVA FIRST")
            return
            
        self.sidebar.update_status("LISTENING...")
        threading.Thread(target=self.voice_worker, daemon=True).start()

    def voice_worker(self):
        try:
            self.assistant.listen()
        except Exception as e:
            print("Voice Error:", e)
            self.safe_update_status("ERROR")

    def manual_capture_photo(self):
        """Called when pressing 'CAPTURE PHOTO' on the left sidebar."""
        if self.assistant is not None:
            frame = self.assistant.get_frame()
            if frame is not None:
                self.camera.save_snapshot(frame, trigger_type="MANUAL")
            else:
                print("Manual Capture Failed: Frame empty.")
        else:
            self.sidebar.update_status("START EVA FIRST")

    def update_gui(self):
        """GUI Loop: Updates video frame + checks for Auto Mood triggers."""
        try:
            if self.assistant is not None:
                current_status = self.assistant.get_status()
                current_emotion = str(self.assistant.get_emotion()).upper()
                current_mood = self.assistant.get_mood()

                self.sidebar.update_status(current_status)
                self.sidebar.update_emotion(current_emotion)
                self.sidebar.update_mood(current_mood)

                frame = self.assistant.get_frame()
                if frame is not None:
                    self.camera.update_frame(frame)

                    target_emotions = ["FEAR", "ANXIOUS", "HAPPY", "SURPRISE", "SAD", "ANGRY"]
                    now = time.time()

                    if current_emotion not in target_emotions:
                        self.last_captured_emotion = None

                    if (
                        self.camera.auto_capture_enabled
                        and current_emotion in target_emotions
                        and current_emotion != self.last_captured_emotion
                        and (now - self.last_auto_time) >= self.camera.capture_cooldown
                    ):
                        self.camera.save_snapshot(frame, trigger_type="AUTO")
                        self.last_captured_emotion = current_emotion
                        self.last_auto_time = now

        except Exception as e:
            print("GUI Refresh Error:", e)

        finally:
            self.root.after(100, self.update_gui)

    def stop_assistant(self):
        try:
            if self.assistant:
                self.assistant.stop()
        except Exception as e:
            print("Stop Error:", e)
        finally:
            self.assistant = None
            self.assistant_thread = None
            self.sidebar.reset()
            self.camera.clear()

    def exit_program(self):
        try:
            self.stop_assistant()
        except Exception as e:
            print("Exit Cleanup Error:", e)
        finally:
            self.root.quit()
            self.root.destroy()


if __name__ == "__main__":
    app = EVA_GUI()
    app.root.mainloop()