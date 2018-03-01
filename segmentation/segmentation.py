import cv2
import numpy as np

# ======================================================================
def draw_rect_around_contours(image, contours):
    print("Drawing rect around contours: " + str(len(contours)))
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        res = cv2.rectangle(image, (x,y), (x+w,y+h), (0,255,0), 2) # green bounding box, 2 pixel width
    return res

def show_img(image, title = 'Sample title'):
    cv2.imshow(title, image)
    cv2.waitKey(0)
# ======================================================================
#ret, thresh = cv2.threshold(im, 100, 255, 0)
# read image in 3 color format

def get_region_proposals(url):
    """Return list of images: segmentation results / region proposals"""

    img = cv2.imread(url, 1) # flag = 1 => "Return a 3-channel color image."
    show_img(img, 'Original image')

    # convert to grayscale
    img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    show_img(img_gray, 'Grayscale image')

    # blur with 3x3 kernel
    img_blured = cv2.blur(img_gray, (3,3));
    show_img(img_blured, 'Blured')

    # Canny edge detection with lower-upper threshold: 100-200
    edges = cv2.Canny(img_blured, 100, 200)
    show_img(edges, 'Canny edges')

    # find contours
    result, contours, hierarchy = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    show_img(result, 'Contours')

    result = draw_rect_around_contours(img, contours)
    show_img(result, 'Final')


if __name__ == "__main__":
    get_region_proposals('../assets/sample2.jpg')