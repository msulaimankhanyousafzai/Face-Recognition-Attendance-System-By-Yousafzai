import cv2
import json
from datetime import datetime
from pathlib import Path

from database import create_database, get_students, record_attendance


ROOT_DIR = Path(__file__).resolve().parent
MODEL_PATH = ROOT_DIR / "models" / "face_model.yml"
LABELS_PATH = ROOT_DIR / "models" / "labels.json"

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


def save_attendance(roll_number, student_name):
    if record_attendance(roll_number):
        time = datetime.now().strftime("%H:%M:%S")
        print(f"Attendance marked: {student_name} - {roll_number} - {time}")
        return True
    return False


# Open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Webcam not found!")
    camera.release()
    raise SystemExit(1)

print("Attendance system started. Press Q to quit.")

try:
    while True:
        success, frame = camera.read()

        if not success:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = detector.detectMultiScale(
            gray, 1.3, 5, minSize=(80, 80)
        )

        for (x, y, w, h) in faces:
            face = gray[y : y + h, x : x + w]
            face = cv2.resize(face, (200, 200))

            label, confidence = recognizer.predict(face)

            if confidence < 65:
                roll_number = label_map.get(str(label))

                student_name = students_by_roll.get(roll_number)
                if student_name:
                    save_attendance(roll_number, student_name)
                    text = f"Present: {student_name} ({roll_number})"
                    color = (0, 255, 0)
                else:
                    text = "Unknown Person"
                    color = (0, 0, 255)
            else:
                text = "Unknown Person"
                color = (0, 0, 255)

            cv2.rectangle(
                frame, (x, y), (x + w, y + h), color, 2
            )

            cv2.putText(
                frame,
                text,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2,
            )

        cv2.imshow("Smart Attendance System", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
finally:
    camera.release()
    cv2.destroyAllWindows()
