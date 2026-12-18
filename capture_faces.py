import argparse
import cv2
import os

parser = argparse.ArgumentParser()
parser.add_argument("--name")
parser.add_argument("--roll-number")
args = parser.parse_args()

# Create dataset folder
os.makedirs("dataset", exist_ok=True)

# Enter student details
name = (args.name if args.name is not None else input("Enter student name: ")).strip()
roll_number = (
    args.roll_number
    if args.roll_number is not None
    else input("Enter roll number: ")
).strip()

if not name or not roll_number:
    print("Name and roll number are required.")
    raise SystemExit(1)

# Create student folder
student_folder = os.path.join("dataset", roll_number)
os.makedirs(student_folder, exist_ok=True)

# Open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Webcam not found!")
    camera.release()
    raise SystemExit(1)

# Load face detector
detector = cv2.CascadeClassifier(
    cv2.data.haarcascades
    + "haarcascade_frontalface_default.xml"
)

count = 0
max_images = 30

print("Look at the camera. Press Q to stop.")

try:
    while count < max_images:
        success, frame = camera.read()

        if not success:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = detector.detectMultiScale(
            gray, 1.3, 5, minSize=(80, 80)
        )

        for (x, y, w, h) in faces:
            cv2.rectangle(
                frame, (x, y), (x + w, y + h), (0, 255, 0), 2
            )

            face = gray[y : y + h, x : x + w]
            face = cv2.resize(face, (200, 200))

            count += 1

            image_path = os.path.join(
                student_folder, f"{count}.jpg"
            )

            cv2.imwrite(image_path, face)

            cv2.putText(
                frame,
                f"Images: {count}/{max_images}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

            break

        cv2.imshow("Student Face Capture", frame)

        if cv2.waitKey(200) & 0xFF == ord("q"):
            break
finally:
    camera.release()
    cv2.destroyAllWindows()

print(f"Captured {count} face images.")
print("Saved in:", student_folder)