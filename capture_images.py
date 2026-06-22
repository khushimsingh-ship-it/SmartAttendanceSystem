import cv2
import os
import time

name = "Khushi"
path = f"dataset/{name}"

os.makedirs(path, exist_ok=True)

cam = cv2.VideoCapture(0)

count = len(os.listdir(path))

print("Capturing images...")

while count < 30:

    ret, frame = cam.read()

    if not ret:
        break

    count += 1

    filename = f"{path}/{count}.jpg"

    cv2.imwrite(filename, frame)

    cv2.imshow("Capture Images", frame)

    print(f"Saved {filename}")

    time.sleep(0.5)

    if cv2.waitKey(1) == 27:
        break

cam.release()
cv2.destroyAllWindows()

print("30 images captured successfully!")