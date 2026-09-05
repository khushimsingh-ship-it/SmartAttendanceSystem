import cv2
import sqlite3
import os
from datetime import datetime


# ---------------- LOAD FACE DETECTOR ----------------

faceCascade = cv2.CascadeClassifier(
    "haarcascade/haarcascade_frontalface_default.xml"
)

if faceCascade.empty():
    print("WARNING: Haar Cascade file could not be loaded.")


# ---------------- LOAD TRAINED MODEL ----------------

recognizer = cv2.face.LBPHFaceRecognizer_create()

recognizer.read(
    "trainer/trainer.yml"
)


# ---------------- ATTENDANCE SESSION ----------------

attendance_marked = set()


# ---------------- GET STUDENT NAME ----------------

def get_student_name(student_id):

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name FROM students WHERE id = ?",
        (student_id,)
    )

    result = cursor.fetchone()

    conn.close()

    if result:
        return result[0]

    return "Unknown"


# ---------------- PROCESS CAMERA FRAME ----------------

def process_frame(frame):

    global attendance_marked

    # Convert image to grayscale
    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    # Detect faces
    faces = faceCascade.detectMultiScale(
        gray,
        scaleFactor=1.2,
        minNeighbors=5,
        minSize=(60, 60)
    )

    # Process every detected face
    for (x, y, w, h) in faces:

        try:

            student_id, confidence = recognizer.predict(
                gray[y:y + h, x:x + w]
            )

        except Exception as e:

            print(
                "Face recognition error:",
                e
            )

            continue


        # ---------------- RECOGNIZED FACE ----------------

        if confidence < 70:

            name = get_student_name(
                student_id
            )

            # Draw rectangle
            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

            # Display name
            cv2.putText(
                frame,
                name,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )


            # ---------------- MARK ATTENDANCE ----------------

            if student_id not in attendance_marked:

                now = datetime.now()

                # Make attendance directory
                os.makedirs(
                    "attendance",
                    exist_ok=True
                )

                attendance_file = (
                    "attendance/attendance.csv"
                )

                # Add attendance record
                with open(
                    attendance_file,
                    "a"
                ) as f:

                    f.write(
                        f"{name},"
                        f"{now.strftime('%d-%m-%Y')},"
                        f"{now.strftime('%H:%M:%S')}\n"
                    )

                attendance_marked.add(
                    student_id
                )

                print(
                    f"Attendance marked for {name}"
                )


    # Return processed image
    return frame