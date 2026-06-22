import cv2
import pandas as pd
import os
from datetime import datetime

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("trainer/trainer.yml")

faceCascade = cv2.CascadeClassifier(
    "haarcascade/haarcascade_frontalface_default.xml"
)

cam = cv2.VideoCapture(0)

os.makedirs("attendance", exist_ok=True)

csv_file = "attendance/attendance.csv"

if not os.path.exists(csv_file):
    pd.DataFrame(columns=["Name", "Date", "Time"]).to_csv(
        csv_file,
        index=False
    )

attendance_marked = False

while True:

    ret, frame = cam.read()

    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = faceCascade.detectMultiScale(
        gray,
        scaleFactor=1.2,
        minNeighbors=5
    )

    for (x, y, w, h) in faces:

        id, confidence = recognizer.predict(
            gray[y:y+h, x:x+w]
        )

        if confidence < 70 and not attendance_marked:

            name = "Khushi"

            now = datetime.now()

            new_row = pd.DataFrame({
                "Name": [name],
                "Date": [now.strftime("%d-%m-%Y")],
                "Time": [now.strftime("%H:%M:%S")]
            })

            new_row.to_csv(
                csv_file,
                mode='a',
                header=False,
                index=False
            )

            attendance_marked = True

            cv2.putText(
                frame,
                "Attendance Marked",
                (50, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

        cv2.rectangle(
            frame,
            (x, y),
            (x+w, y+h),
            (0, 255, 0),
            2
        )

    cv2.imshow("Smart Attendance System", frame)

    if cv2.waitKey(1) == 27:
        break

cam.release()
cv2.destroyAllWindows()