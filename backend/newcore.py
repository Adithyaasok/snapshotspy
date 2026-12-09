import os
import cv2
import numpy as np
from datetime import datetime
import time
from plyer import notification
from ultralytics import YOLO
import uuid
import pickle
import face_recognition
from database import *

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
        
        yolo_weights = os.path.join(self.HOME, "yolov3_training_2000.weights")
        yolo_cfg = os.path.join(self.HOME, "yolov3_testing.cfg")
        self.weapon_net = cv2.dnn.readNet(yolo_weights, yolo_cfg)
        self.weapon_classes = ["weapon"]
        self.weapon_layer_names = self.weapon_net.getLayerNames()
        self.weapon_output_layers = [self.weapon_layer_names[i[0] - 1] for i in self.weapon_net.getUnconnectedOutLayers()]
        self.weapon_colors = np.random.uniform(0, 255, size=(len(self.weapon_classes), 3))
        self.face_classifier = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_alt.xml')
        
        faces_pickle_path = os.path.join(self.HOME, 'faces.pickles')
        if os.path.exists(faces_pickle_path):
            self.face_data = pickle.loads(open(faces_pickle_path, "rb").read())
        else:
            self.face_data = {"encodings": [], "names": []}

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

    def process_frame(self, frame, uid):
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

        self.detect_weapon(display_frame, uid)
        self.detect_face(display_frame, uid)

        return display_frame

    def detect_weapon(self, img, uid):
        if len(img.shape) == 2:
            height, width = img.shape
            channels = 1
        else:
            height, width, channels = img.shape
        blob = cv2.dnn.blobFromImage(img, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
        self.weapon_net.setInput(blob)
        outs = self.weapon_net.forward(self.weapon_output_layers)

        class_ids = []
        confidences = []
        boxes = []
        for out in outs:
            for detection in out:
                scores = detection[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                if confidence > 0.5:
                    center_x = int(detection[0] * width)
                    center_y = int(detection[1] * height)
                    w = int(detection[2] * width)
                    h = int(detection[3] * height)
                    x = int(center_x - w / 2)
                    y = int(center_y - h / 2)
                    boxes.append([x, y, w, h])
                    confidences.append(float(confidence))
                    class_ids.append(class_id)

        indexes = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)

        if isinstance(indexes, np.ndarray) and len(indexes) > 0:  # Check if indexes is a valid array
            for i in indexes.flatten():
                x, y, w, h = boxes[i]
                label = str(self.weapon_classes[class_ids[i]])
                color = self.weapon_colors[class_ids[i]]
                cv2.rectangle(img, (x, y), (x + w, y + h), color, 2)
                cv2.putText(img, label, (x, y + 30), cv2.FONT_HERSHEY_PLAIN, 3, color, 3)
                path = "static/video/" + str(uuid.uuid4()) + ".png"
                cv2.imwrite(path, img)
                q = "insert into request values(null,'%s','request','%s','0','pending','Video')" % (uid, path)
                insert(q)
        elif indexes is not None:
            print("No weapons detected in this frame.")

    def detect_face(self, img, uid):
        size = 4
        im = cv2.flip(img, 1, 0)
        mini = cv2.resize(im, (int(im.shape[1] / size), int(im.shape[0] / size)))
        faces = self.face_classifier.detectMultiScale(mini)

        for f in faces:
            (x, y, w, h) = [v * size for v in f]
            cv2.rectangle(im, (x, y), (x + w, y + h), (0, 255, 0), 4)
            sub_face = im[y:y + h, x:x + w]
            FaceFileName = "static/test.jpg"
            cv2.imwrite(FaceFileName, sub_face)
            val = self.rec_face_image(FaceFileName)
            str1 = "".join(val)
            val = str1.replace("'", "")

            q = "select * from facescheck where user_id='%s' and facescheck_id='%s'" % (uid, val)
            res = select(q)
            if res:
                face = "Face Detected: " + res[0]['name']
                cv2.putText(im, face, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            else:
                path = "static/video/" + str(uuid.uuid4()) + ".png"
                cv2.imwrite(path, sub_face)
                q = "insert into request values(null,'%s','request','%s','0','pending','Video')" % (uid, path)
                insert(q)
                cv2.putText(im, "Unknown Face", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
        img[:] = im

    def rec_face_image(self, imagepath):
        image = cv2.imread(imagepath)
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        boxes = face_recognition.face_locations(rgb, model='hog')
        encodings = face_recognition.face_encodings(rgb, boxes)
        names = []
        for encoding in encodings:
            matches = face_recognition.compare_faces(self.face_data["encodings"], encoding, tolerance=0.4)
            name = "Unknown"
            if True in matches:
                matchedIdxs = [i for (i, b) in enumerate(matches) if b]
                counts = {}
                for i in matchedIdxs:
                    name = self.face_data["names"][i]
                    counts[name] = counts.get(name, 0) + 1
                if len(counts) >= 1:
                    name = max(counts, key=counts.get)
            if name != "Unknown":
                names.append(name)
        return names

    def process_video(self, source=1, uid=1):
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
            processed_frame = self.process_frame(frame, uid)
            if processed_frame is None:
                continue

            cv2.imshow('Violence Detection', processed_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()

def detectionofviolence(source=1, uid=1):
    try:
        detector = ViolenceDetector()
        print("Starting violence detection...")
        detector.process_video(source, uid)
        print("\nStopping detection...")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # Example usage:
    # To use webcam (source=0) and user ID 1:
    detectionofviolence(1, 1)

    # To use a video file (source="path/to/your/video.mp4") and user ID 2:
    # detectionofviolence("path/to/your/video.mp4", 2)