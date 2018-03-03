from pathlib import Path
import cv2
from sys import argv

IMG_WIDTH, IMG_HEIGHT = 224, 224

# Get path where images-to-be-resized are stored
# Default: ./data
if len(argv) == 1:
    image_path = "./data"
else:
    image_path = argv[1]
pathlist = Path(image_path).glob("**/*.jpg")

# Iterate in path, resize each image, and save
for path in pathlist:
    path = str(path)
    img = cv2.imread(path)
    resized = cv2.resize(img, (IMG_WIDTH, IMG_HEIGHT))
    cv2.imwrite(path, resized)
    print("--Resizing: " + path + " -- done")

