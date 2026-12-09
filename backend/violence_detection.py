import os
import glob
from ultralytics import YOLO
import cv2
import numpy as np
from datetime import datetime
import time
from plyer import notification  # For desktop notifications

class ViolenceDetector:
    def __init__(self):
        self.HOME = os.path.dirname(os.path.abspath(__file__))
        # Ensure weight directory exists
        os.makedirs(os.path.join(self.HOME, "weight"), exist_ok=True)
        
        # Check if model exists, if not, notify user
        model_path = f"{self.HOME}/weight/best.pt"
        if not os.path.exists(model_path):
            print(f"Warning: Model file not found at {model_path}")
            print("Please ensure you have trained the model and placed it in the weight directory")
        
        self.model = YOLO(model_path)
        self.conf_threshold = 0.25
        self.video_writer = None
        self.headless = False
        self.violence_counter = 0
        self.state = "NORMAL"
        self.last_incident_time = None
        self.min_time_between_saves = 5  # Minimum seconds between incident saves
        self.last_check_time = time.time()
        self.check_interval = 5  # Check every 15 seconds
        self.last_notification_time = time.time()
        self.notification_cooldown = 15  # Cooldown for notifications (15 seconds)

    def notify_violence(self, frame_path):
        current_time = time.time()
        if current_time - self.last_notification_time >= self.notification_cooldown:
            try:
                notification.notify(
                    title='⚠️ Violence Detected!',
                    message=f'Violence detected at {datetime.now().strftime("%H:%M:%S")}',
                    app_icon=None,  # e.g. 'C:\\icon_32x32.ico'
                    timeout=5,  # seconds
                )
                self.last_notification_time = current_time
                print(f"Violence alert sent! Frame saved: {frame_path}")
            except Exception as e:
                print(f"Could not send notification: {e}")

    def save_incident(self, frame):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        incident_dir = os.path.join(self.HOME, "incidents")
        os.makedirs(incident_dir, exist_ok=True)
        
        # Save frame with timestamp
        frame_path = os.path.join(incident_dir, f"violence_{timestamp}.jpg")
        cv2.imwrite(frame_path, frame)
        
        # Send notification with frame
        self.notify_violence(frame_path)
        return frame_path

    def process_frame(self, frame):
        if frame is None:
            return None
            
        current_time = time.time()
        should_check = current_time - self.last_check_time >= self.check_interval
        
        display_frame = frame.copy()
        frame_height, frame_width = frame.shape[:2]
        
        # Only process for violence detection every 15 seconds
        if should_check:
            self.last_check_time = current_time
            results = self.model.predict(frame, conf=self.conf_threshold)[0]
            
            violence_detected = False
            # Process detection results
            for box in results.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                confidence = float(box.conf[0])
                class_id = int(box.cls[0])
                class_name = results.names[class_id]
                
                if class_name == 'Violence' and confidence > self.conf_threshold:
                    violence_detected = True
                    color = (0, 0, 255)  # Red for violence
                    # Save frame and notify if violence detected
                    saved_path = self.save_incident(display_frame)
                    print(f"Violence detected! Frame saved to: {saved_path}")
                else:
                    color = (0, 255, 0)  # Green for normal
                
                # Draw detection box
                cv2.rectangle(display_frame, (x1, y1), (x2, y2), color, 2)
                accuracy = confidence * 100
                label = f'{"Violence" if violence_detected else "Normal"}: {accuracy:.1f}%'
                cv2.putText(display_frame, label, (x1, y1 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        # Always show status
        next_check = self.check_interval - (current_time - self.last_check_time)
        status_text = f"Next check in: {int(next_check)}s"
        cv2.putText(display_frame, status_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        return display_frame

    def process_video(self, source=1, headless=False):
        self.headless = headless
        
        # Try different methods to open camera
        cap = None
        camera_methods = [
            lambda: cv2.VideoCapture(source, cv2.CAP_DSHOW),  # Try DirectShow first
            lambda: cv2.VideoCapture(source),                 # Default method
            lambda: cv2.VideoCapture(source, cv2.CAP_ANY)     # Any available API
        ]
        
        for method in camera_methods:
            try:
                cap = method()
                if cap.isOpened():
                    print("Successfully opened camera")
                    break
            except Exception as e:
                print(f"Method failed: {e}")
                if cap is not None:
                    cap.release()
        
        if cap is None or not cap.isOpened():
            print("Error: Could not open camera")
            return
            
        # Set camera properties
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        print("Camera feed started. Press 'q' to quit.")
        
        try:
            # Create resizable window
            cv2.namedWindow('Violence Detection', cv2.WINDOW_NORMAL)
            cv2.resizeWindow('Violence Detection', 800, 600)
            
            print("Violence detection started. Checking every 15 seconds.")
            print("Press 'q' to quit")
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("Failed to grab frame")
                    continue
                
                # Flip frame for more natural viewing
                frame = cv2.flip(frame, 1)
                
                # Process frame
                processed_frame = self.process_frame(frame)
                if processed_frame is None:
                    continue
                
                # Show the frame
                cv2.imshow('Violence Detection', processed_frame)
                
                # Break on 'q' press
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                    
        finally:
            cap.release()
            cv2.destroyAllWindows()

    def process_image(self, image_path):
        """Process a single image file"""
        frame = cv2.imread(image_path)
        if frame is None:
            print(f"Error loading image: {image_path}")
            return None
        
        processed_frame = self.process_frame(frame)
        
        # Save the processed image
        output_dir = os.path.join(self.HOME, "processed_images")
        os.makedirs(output_dir, exist_ok=True)
        
        filename = os.path.basename(image_path)
        output_path = os.path.join(output_dir, f"processed_{filename}")
        cv2.imwrite(output_path, processed_frame)
        print(f"Processed image saved to: {output_path}")
        
        return processed_frame

def train_model():
    """Function to train the violence detection model"""
    HOME = os.getcwd()
    print(f"Working directory: {HOME}")
    
    try:
        # Import Roboflow (it should be installed)
        from roboflow import Roboflow
        
        # Create datasets directory
        os.makedirs(os.path.join(HOME, 'datasets'), exist_ok=True)
        os.chdir(os.path.join(HOME, 'datasets'))
        
        # Download dataset from Roboflow
        rf = Roboflow(api_key="5NzzOj4ngPyotxgJWGUu")
        project = rf.workspace("project-hw9bc").project("smart-schools-using-ai-and-iot3")
        dataset = project.version(1).download("yolov8")
        
        # Change back to home directory
        os.chdir(HOME)
        
        # Make weight directory
        os.makedirs(os.path.join(HOME, 'weight'), exist_ok=True)
        
        # Train the model
        print("Training model...")
        os.system(
            f"yolo task=detect mode=train model=yolov8s.pt data={dataset.location}/data.yaml epochs=12 imgsz=800 plots=True")
        
        # Copy the best weights to the weight directory
        import shutil
        best_weights = f"{HOME}/runs/detect/train/weights/best.pt"
        if os.path.exists(best_weights):
            shutil.copy(best_weights, f"{HOME}/weight/best.pt")
            print(f"Best weights saved to {HOME}/weight/best.pt")
        else:
            print(f"Warning: Could not find weights at {best_weights}")
        
        print("Model training complete!")
        
    except Exception as e:
        print(f"Error training model: {e}")
        print("Please ensure you have the required packages installed:")
        print("pip install ultralytics==8.0.20 roboflow opencv-python numpy")

def main():
    try:
        detector = ViolenceDetector()
        print("Starting violence detection with 15-second interval checks...")
        detector.process_video(source=0)
    except KeyboardInterrupt:
        print("\nStopping detection...")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()