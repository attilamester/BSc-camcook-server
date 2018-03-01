from pathlib import Path
import cv2

IMG_WIDTH, IMG_HEIGHT = 224, 224

pathlist = Path("./data").glob("**/*.jpg")

for path in pathlist:
    path = str(path)
    img = cv2.imread(path)
    resized = cv2.resize(img, (IMG_WIDTH, IMG_HEIGHT))
    cv2.imwrite(path, resized)
    print("--Resizing: " + path + " -- done")

