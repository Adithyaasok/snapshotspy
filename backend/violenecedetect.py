import os
import cv2
import numpy as np
from datetime import datetime
import time
from plyer import notification
from ultralytics import YOLO

class ViolenceDetector:
    def __init__(self):
        self.HOME = os.path.dirname(os.path.abspath(__file__))
        os.makedirs(os.path.join(self.HOME, "weight"), exist_ok=True)
        model_path = os.path.join(self.HOME, "weight", "best.pt")
        if not os.path.exists(model_path):
            print(f"Warning: Model file not found at {model_path}")
        self.model = YOLO(model_path)
        self.conf_threshold = 0.25
        self.last_notification_time = time.time()
        self.notification_cooldown = 15

    def notify_violence(self, frame_path):
        current_time = time.time()
        if current_time - self.last_notification_time >= self.notification_cooldown:
            try:
                notification.notify(
                    title='⚠️ Violence Detected!',
                    message=f'Violence detected at {datetime.now().strftime("%H:%M:%S")}',
                    timeout=5,
                )
                self.last_notification_time = current_time
                print(f"Violence alert sent! Frame saved: {frame_path}")
            except Exception as e:
                print(f"Could not send notification: {e}")

    def save_incident(self, frame):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        incident_dir = os.path.join(self.HOME, "incidents")
        os.makedirs(incident_dir, exist_ok=True)
        frame_path = os.path.join(incident_dir, f"violence_{timestamp}.jpg")
        cv2.imwrite(frame_path, frame)
        self.notify_violence(frame_path)
        return frame_path

    def process_frame(self, frame):
        if frame is None:
            return None
        display_frame = frame.copy()
        results = self.model.predict(frame, conf=self.conf_threshold)[0]
        
        for box in results.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            confidence = float(box.conf[0])
            class_id = int(box.cls[0])
            class_name = results.names[class_id]

            if class_name == 'Violence' and confidence > self.conf_threshold:
                cv2.rectangle(display_frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                saved_path = self.save_incident(display_frame)
                print(f"Violence detected! Frame saved to: {saved_path}")

        return display_frame

    def process_video(self, source=1):
        cap = cv2.VideoCapture(source)
        if not cap.isOpened():
            print("Error: Could not open camera")
            return

        cv2.namedWindow('Violence Detection', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('Violence Detection', 800, 600)

        print("Violence detection started. Press 'q' to quit.")

        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame")
                continue

            frame = cv2.flip(frame, 1)
            processed_frame = self.process_frame(frame)
            if processed_frame is None:
                continue

            cv2.imshow('Violence Detection', processed_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()
def detectionofviolence():
    try:
        detector = ViolenceDetector()
        print("Starting violence detection...")
        detector.process_video()
        videodetection(1, 1)
        print("\nStopping detection...")
    except Exception as e:
        print(f"Error: {e}")


detectionofviolence()