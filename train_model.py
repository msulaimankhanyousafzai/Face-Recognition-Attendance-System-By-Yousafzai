import cv2
import json
from pathlib import Path

import numpy as np

from database import create_database, get_students


# Dataset and model folders
ROOT_DIR = Path(__file__).resolve().parent
DATASET_DIR = ROOT_DIR / "dataset"
MODEL_DIR = ROOT_DIR / "models"

MODEL_DIR.mkdir(exist_ok=True)
create_database()

# Check OpenCV face module
if not hasattr(cv2, "face"):
    print("Error: Install opencv-contrib-python.")
    raise SystemExit(1)

if not DATASET_DIR.is_dir():
    print("No dataset folder found. Run capture_faces.py first.")
    raise SystemExit(1)

faces = []
labels = []
label_map = {}
registered_roll_numbers = {student[2] for student in get_students()}

# Assign a numeric label to each student
for roll_number in sorted(registered_roll_numbers):
    student_path = DATASET_DIR / roll_number
    if not student_path.is_dir():
        continue

    student_faces = []
    for image_path in student_path.iterdir():
        if image_path.suffix.lower() not in (".jpg", ".jpeg", ".png"):
            continue

        image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)

        if image is None:
            continue

        image = cv2.resize(image, (200, 200))
        student_faces.append(image)

    if student_faces:
        label = len(label_map)
        label_map[label] = roll_number
        faces.extend(student_faces)
        labels.extend([label] * len(student_faces))

# Check dataset
if len(faces) == 0:
    print("No face images found in dataset!")
    raise SystemExit(1)

# Create LBPH recognizer
recognizer = cv2.face.LBPHFaceRecognizer_create()

# Train model
recognizer.train(faces, np.asarray(labels, dtype=np.int32))

# Save trained model
recognizer.save(str(MODEL_DIR / "face_model.yml"))

# Save student label information
with (MODEL_DIR / "labels.json").open("w", encoding="utf-8") as file:
    json.dump(label_map, file, indent=4)

print("Face recognition model trained successfully!")
print("Total images:", len(faces))
print("Total students:", len(label_map))
