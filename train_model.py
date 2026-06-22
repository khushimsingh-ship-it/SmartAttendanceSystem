import cv2
import os
import numpy as np

dataset_path = "dataset/Khushi"

faces = []
ids = []

for image in os.listdir(dataset_path):

    img_path = os.path.join(dataset_path, image)

    img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)

    faces.append(img)

    ids.append(1)


recognizer = cv2.face.LBPHFaceRecognizer_create()

recognizer.train(faces, np.array(ids))

os.makedirs("trainer", exist_ok=True)

recognizer.save("trainer/trainer.yml")

print("Model trained successfully")