"""
=========================================
camera.py
EVA Camera Module
Version 5.2
=========================================
"""

import cv2
import platform
import time
import numpy as np
import config


class Camera:

    def __init__(self):

        self.cap = None

        if platform.system() == "Windows":
            self.backend = cv2.CAP_DSHOW
        else:
            self.backend = cv2.CAP_ANY
    # ======================================
    # Start Camera
    # ======================================

    def start(self):

        print("=" * 50)
        print("Opening EVA Camera...")
        print("=" * 50)

        indexes = getattr(
            config,
            "CAMERA_INDEXES",
            [config.CAMERA_ID]
        )

        for index in indexes:

            print(f"Trying Camera {index}...")

            cap = cv2.VideoCapture(index, self.backend)

            if not cap.isOpened():
                cap.release()
                continue

            cap.set(
                cv2.CAP_PROP_FRAME_WIDTH,
                config.CAMERA_WIDTH
            )

            cap.set(
                cv2.CAP_PROP_FRAME_HEIGHT,
                config.CAMERA_HEIGHT
            )

            cap.set(
                cv2.CAP_PROP_FPS,
                config.CAMERA_FPS
            )

            cap.set(
                cv2.CAP_PROP_BUFFERSIZE,
                1
            )

            for _ in range(20):

                ret, frame = cap.read()

                if ret and frame is not None:

                    self.cap = cap

                    print("Camera Connected")

                    return True

                time.sleep(0.1)

            cap.release()

        print("ERROR : Camera not found")

        return False
       # ======================================
    # Improve Frame
    # ======================================

    def improve_frame(self, frame):

        frame = cv2.flip(frame, 1)

        frame = cv2.convertScaleAbs(
            frame,
            alpha=1.2,
            beta=30
        )

        kernel = np.array(
            [
                [0, -1, 0],
                [-1, 5, -1],
                [0, -1, 0]
            ]
        )

        frame = cv2.filter2D(
            frame,
            -1,
            kernel
        )

        return frame


    # ======================================
    # Get Frame
    # ======================================

    def get_frame(self):

        if self.cap is None:
            return None

        if not self.cap.isOpened():
            return None

        ret, frame = self.cap.read()

        if not ret:
            return None

        return self.improve_frame(frame) 
    # ======================================
    # Stop Camera
    # ======================================

    def stop(self):

        if self.cap is not None:

            if self.cap.isOpened():

                self.cap.release()

                print("Camera Released")

        self.cap = None

        cv2.destroyAllWindows()

        cv2.waitKey(1)


    # ======================================
    # Camera Status
    # ======================================

    def is_opened(self):

        return (
            self.cap is not None
            and self.cap.isOpened()
        )
# ==========================================
# Wrapper Functions
# (Backward Compatibility)
# ==========================================

def start_camera():

    camera = Camera()

    if camera.start():

        return camera

    return None


def get_frame(camera):

    if camera is None:
        return None

    return camera.get_frame()


def stop_camera(camera):

    if camera is None:
        return

    camera.stop()
# ==========================================
# Camera Test
# ==========================================

if __name__ == "__main__":

    cam = Camera()

    if not cam.start():

        print("Camera Test Failed")

        exit()

    prev = time.time()

    while True:

        frame = cam.get_frame()

        if frame is not None:

            now = time.time()

            fps = 1 / (now - prev)

            prev = now

            cv2.putText(
                frame,
                f"FPS : {fps:.1f}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

            cv2.imshow(
                "EVA Camera",
                frame
            )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cam.stop()