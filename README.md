# SnapshotSpy — AI-Based Home Security & Threat Detection System

A Python-based home security and surveillance application built with **Flask**, **OpenCV**, **Face Recognition**, **YOLOv8**, **YOLOv3**, **MySQL**, and an **Android** companion app. It identifies authorized vs. unknown visitors, monitors feeds for violence or weapons, logs incidents with location data, and sends real-time alerts.

---

## Core Modules

- **Face Recognition (`facedetect.py`, `facedetection.py`):** Encodes authorized household faces and criminal watchlists (`faces.pickles`), then matches incoming camera/video frames using `face_recognition` (HOG) and Haar Cascades.
- **Violence & Weapon Detection (`newcore.py`, `violence_detection.py`, `weapon_detection.py`):** Runs **YOLOv8** (`weight/best.pt`) for violence detection and **YOLOv3** (`yolov3_testing.cfg` + `yolov3_training_2000.weights`) for weapon detection, saving incident frames and triggering desktop alerts (`plyer`).
- **Web Portal (`main.py`, `admin.py`, `police.py`, `user.py`):** Separate Flask blueprints for **User** (register known faces, upload videos/run monitoring), **Police** (manage watchlists and handle forwarded alerts), and **Admin** (manage users, police, and incident logs).
- **Mobile API & Android Client (`api.py`, `android/`):** REST endpoints consumed by the Java/Gradle Android client so users and responders can receive and review alerts on mobile.

---

## Tech Stack

- **Backend & Web:** Python, Flask, HTML5, CSS3, JavaScript
- **Computer Vision & AI:** OpenCV, `face_recognition`, Ultralytics YOLOv8, YOLOv3 DNN, scikit-learn, NumPy
- **Database:** MySQL (`database/schema.sql`)
- **Mobile Client:** Java, Android SDK, Gradle (`android/`)

---

## Project Structure

```text
SnapshotSpy/
├── backend/                    # Flask app, CV/ML pipelines, templates & static assets
│   ├── main.py                 # Entry point (runs Flask server on port 5450)
│   ├── database.py             # MySQL connector (reads SNAPSHOTSPY_DB_* env vars)
│   ├── newcore.py              # Combined violence, weapon & face detection pipeline
│   ├── facedetect.py           # Face encoding & recognition helpers
│   ├── violence_detection.py   # YOLOv8 violence detector
│   ├── weapon_detection.py     # YOLOv3 weapon detector
│   ├── api.py                  # Mobile API blueprint (/api)
│   ├── templates/              # HTML templates
│   └── static/                 # CSS, JS, fonts & UI assets
├── android/                    # Java/Gradle Android client
├── database/
│   └── schema.sql              # MySQL schema & default admin seed
├── notebooks/
│   └── YOLOv8_Violence_Detection.ipynb
└── requirements.txt
```

---

## Running Locally

1. **Clone the repository**
   ```bash
   git clone https://github.com/Adithyaasok/SnapshotSpy.git
   cd SnapshotSpy
   ```

2. **Set up MySQL**
   - Import `database/schema.sql` into MySQL (`videoeliha` database).
   - Set your MySQL password via environment variable (defaults to empty password on `localhost` as `root`):
     ```powershell
     $env:SNAPSHOTSPY_DB_PASS="your_mysql_password"
     ```
   - Default web admin login: `admin` / `admin`

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   > Note: `face-recognition` requires `dlib` (on Windows, Visual Studio C++ Build Tools or a prebuilt wheel may be needed).

4. **Add Model Weights (excluded from Git due to file size)**
   - Place YOLOv8 violence weights at `backend/weight/best.pt`
   - Place YOLOv3 weapon weights at `backend/yolov3_training_2000.weights`

5. **Start the Flask server**
   ```bash
   cd backend
   python main.py
   ```
   Open `http://localhost:5450` in your browser.

6. **Android App (Optional)**
   - Open `android/` in Android Studio, let Gradle sync, and enter your PC's local IP address in **IP Settings** (`Ipsettings.java`) so the app can reach port `5450`.
