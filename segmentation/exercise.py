import cv2
import numpy as np

# ======================================================================
def draw_rect_around_contours(image, contours):
    print("Drawing rect around contours: " + str(len(contours)))
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        res = cv2.rectangle(img, (x,y), (x+w,y+h), (0,255,0), 2) # green bounding box, 2 pixel width
        cv2.imshow('Trials', res)

# ======================================================================


img = cv2.imread('../assets/sample2.jpg', 0) # flag: 0 => return grayscale image
# px = img[100, 100]
# print(px)
# print(img.shape)

ret, thresh = cv2.threshold(img, 127, 255, 0)
im2, contours, hierarchy = cv2.findContours(thresh, 1, 2)


#cv2.drawContours(img, contours, -1, (255, 0, 0), 2)

# for cnt in contours:
#     x, y, w, h = cv2.boundingRect(cnt)
#     res = cv2.rectangle(img, (x,y), (x+w,y+h), (0,255,0), 2) # green bounding box, 2 pixel width
#     cv2.imshow('Trials', res)
#     cv2.waitKey(0)


im = cv2.imread('../assets/sample2.jpg', 1)
#imgray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
ret, thresh = cv2.threshold(im, 127, 255, 1)
im2, contours, hierarchy = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

draw_rect_around_contours(img, contours)
cv2.waitKey(0)

    