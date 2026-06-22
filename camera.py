import cv2
import sqlite3
from datetime import datetime

# Load OpenCV face detector
faceCascade = cv2.CascadeClassifier(
    "haarcascade/haarcascade_frontalface_default.xml"
)

# Load trained model
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("trainer/trainer.yml")

cam = cv2.VideoCapture(0)

attendance_marked = set()


# ---------------- GET NAME FROM DATABASE ----------------
def get_student_name(student_id):
    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM students WHERE id = ?", (student_id,))
    result = cursor.fetchone()

    conn.close()

    if result:
        return result[0]
    else:
        return "Unknown"


# ---------------- GENERATE VIDEO FRAMES ----------------
def generate_frames():

    global attendance_marked

    while True:

        success, frame = cam.read()
        if not success:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = faceCascade.detectMultiScale(
            gray,
            scaleFactor=1.2,
            minNeighbors=5
        )

        for (x, y, w, h) in faces:

            id, confidence = recognizer.predict(gray[y:y+h, x:x+w])

            if confidence < 70:

                name = get_student_name(id)

                # Draw rectangle
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

                cv2.putText(frame, name, (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8, (0, 255, 0), 2)

                # Mark attendance only once per session
                if id not in attendance_marked:

                    now = datetime.now()

                    with open("attendance/attendance.csv", "a") as f:
                        f.write(f"{name},{now.strftime('%d-%m-%Y')},{now.strftime('%H:%M:%S')}\n")

                    attendance_marked.add(id)

                    print(f"Attendance marked for {name}")

        # Encode frame
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')