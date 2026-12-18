import cv2
import json
from pathlib import Path

from database import create_database, get_students

ROOT_DIR = Path(__file__).resolve().parent
MODEL_PATH = ROOT_DIR / "models" / "face_model.yml"
LABELS_PATH = ROOT_DIR / "models" / "labels.json"

# Check model files
if not MODEL_PATH.is_file() or not LABELS_PATH.is_file():
    print("Model files not found! Train the model first.")
    raise SystemExit(1)

create_database()
students_by_roll = {
    roll_number: name
    for _, name, roll_number, _, _, _ in get_students()
}

# Load trained model
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read(str(MODEL_PATH))

# Load student labels
with LABELS_PATH.open("r", encoding="utf-8") as file:
    label_map = json.load(file)

# Load face detector
detector = cv2.CascadeClassifier(
    cv2.data.haarcascades
    + "haarcascade_frontalface_default.xml"
)

# Open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Webcam not found!")
    camera.release()
    raise SystemExit(1)

print("Face recognition started. Press Q to quit.")

try:
    while True:
        success, frame = camera.read()

        if not success:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        detected_faces = detector.detectMultiScale(
            gray,
            scaleFactor=1.3,
            minNeighbors=5,
            minSize=(80, 80)
        )

        for (x, y, w, h) in detected_faces:
            face = gray[y : y + h, x : x + w]
            face = cv2.resize(face, (200, 200))

            label, confidence = recognizer.predict(face)

            # Lower confidence means a closer match
            if confidence < 65:
                roll_number = label_map.get(str(label))
                student_name = students_by_roll.get(roll_number)
                if student_name:
                    display_text = f"{student_name} ({roll_number})"
                    color = (0, 255, 0)
                else:
                    display_text = "Unknown Person"
                    color = (0, 0, 255)
            else:
                display_text = "Unknown Person"
                color = (0, 0, 255)

            cv2.rectangle(
                frame, (x, y), (x + w, y + h), color, 2
            )

            cv2.putText(
                frame,
                display_text,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

        cv2.imshow("Smart Attendance - Face Recognition", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
finally:
    camera.release()
    cv2.destroyAllWindows()
