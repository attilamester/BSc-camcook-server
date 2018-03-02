import cv2
import numpy as np

# ======================================================================
def extract_main_regions(image, contours, hierarchy):
    """
    Extracts main regions from a fridge-image, eg. the shelves, or the door, or other main, big, important parts
    The idea:
        - sort contours according to their width, keeping order with hierarchy list
        TODO:
        - using the hierarchy list, find regions which have children of same width (this could mean, these children are eg. shelves)
        - NOTE: this may not work on all fridges, maybe examining all main parts is a more certain method
    """

    # Create contour-bounding-rect-object list: [(x, y, w, h), ...]
    contours = list(map(
        lambda contour: cv2.boundingRect(contour)
    , contours))

    # Sort contours by size of their bounding rect: widest the first 
    # !! with reference to hierarchy list !!
    hierarchy = hierarchy[0].tolist() # originally, it's a numpy matrix
    zipped = zip(contours, hierarchy)
    zipped = sorted(zipped, key = 
        lambda ensemble: ensemble[0][2]
        # ensemble:: ((x,y,w,h), [hierarhy])
        # width is 3rd. element in contour
    , reverse = True)
    CONTOURS, HIERARCHY = zip(*zipped)
    
    regions = []
    # iterate through contours, biggest the first
    for contour, hierarchy in zip(CONTOURS, HIERARCHY):
        region = get_region_of_contour(image, contour)
        if region != None
            regions.append(region)

        # children = get_children_of_contour(CONTOURS, HIERARCHY, hierarchy)
        # print("Children: " + str(len(children)))
        # childNo = 1
        # for ch in children:
        #     cnt = ch[0]
        #     region = get_region_of_contour(image, cnt)
        #     show_img(region, 'Child region ' + str(childNo))
        #     childNo += 1

        #cv2.rectangle(image, (x,y), (x+w,y+h), (0,255,0), 2) # green bounding box, 2 pixel width
    return regions

def get_region_of_contour(image, contour):
    x, y, w, h = contour
    if (w < 30 or h < 30):
        return None
    
    region_proposal = image[y : (y + h), x : (x + w)]
    return region_proposal

def get_children_of_contour(CONTOURS, HIERARCHY, hierarchy):
    """Return list of contour-children of i.th contour from contour list"""
    first_child_index = hierarchy[2]
    if first_child_index == -1:
        return []
    
    children = []
    child = (CONTOURS[first_child_index], HIERARCHY[first_child_index])
    children.append(child)
    while child[1][0] != -1:
        child = (CONTOURS[child[1][0]], HIERARCHY[child[1][0]])
        children.append(child)
    return children

def show_img(image, title = 'Sample title', wait = True):
    cv2.imshow(title, image)
    if wait:
        cv2.waitKey(0)
# ======================================================================
#ret, thresh = cv2.threshold(im, 100, 255, 0)
# read image in 3 color format

# Curve: is a continuous set of same intensity pixels on the image
# Contour: is a numpy array of points, bounding some curve on the image -> is applied on binary images: black-white

def get_region_proposals(url):
    """Return list of images: segmentation results / region proposals"""

    img = cv2.imread(url, 1) # flag = 1 => "Return a 3-channel color image."
    #show_img(img, 'Original image')
    
    # convert to grayscale
    img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    #show_img(img_gray, 'Grayscale image')

    # blur with 3x3 kernel
    img_blured = cv2.blur(img_gray, (2, 2));
    #show_img(img_blured, 'Blured')

    # Canny edge detection with lower-upper threshold: 100-200
    edges = cv2.Canny(img_blured, 50, 130)
    show_img(edges, 'Canny edges')

    # find contours
    return_image_same_as_input, contours, hierarchy = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    main_regions = extract_main_regions(img, contours, hierarchy)
    show_img(img, 'Final')

if __name__ == "__main__":
    get_region_proposals('../assets/sample.jpg')
