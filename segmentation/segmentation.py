import cv2
import numpy as np
import os, shutil, sys

# Add project root to path to find sibling packages
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from server import config

OBJECT_PROPOSALS_DIR = os.path.join(config.PROJECT_ROOT, "./segmentation/tmp_object_proposals")
CANNY_FIRST_THRESHOLD_BOTTOM,  CANNY_FIRST_THRESHOLD_UPPER  = 100, 200
CANNY_SECOND_THRESHOLD_BOTTOM, CANNY_SECOND_THRESHOLD_UPPER = 50, 120


# ======================================================================
# Notes:
# ======================================================================
# ret, thresh = cv2.threshold(im, 100, 255, 0)
# Curve: is a continuous set of same intensity pixels on the image
# Contour: is a numpy array of points, bounding some curve on the image -> is applied on binary images: black-white



# ======================================================================
# Core : Process regions
# ======================================================================
def extract_main_regions(image, contours, hierarchy, draw = False):
    """
    Extracts main regions from a fridge-image, eg. the shelves, or the door, or other main, big, important parts
    
    The idea:
        - sort contours according to their width, keeping order with hierarchy list
        TODO:
        - using the hierarchy list, find regions which have children of same width (this could mean, these children are eg. shelves)
        - NOTE: this may not work on all fridges, maybe examining all main parts is a more certain method
    
    If draw is set, draws extracted main region on input image
    """
    if draw:
        tmp_img = np.copy(image)
    else:
        tmp_img = image

    # Create contour-bounding-rect-object list: [(x, y, w, h), ...]
    contours = list(map(
        lambda contour: cv2.boundingRect(contour)
    , contours))

    # Sort contours by size of their bounding rect: widest the first 
    # !! with reference to hierarchy list !!
    hierarchy = hierarchy[0].tolist() # originally, it"s a numpy matrix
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
        if len(region) == 0:
            continue
        regions.append(region)

        # children = get_children_of_contour(CONTOURS, HIERARCHY, hierarchy)
        # print("Children: " + str(len(children)))
        # childNo = 1
        # for ch in children:
        #     cnt = ch[0]
        #     region = get_region_of_contour(image, cnt)
        #     show_img(region, "Child region " + str(childNo))
        #     childNo += 1
        if draw:
            x, y, w, h = contour
            cv2.rectangle(tmp_img, (x,y), (x+w,y+h), (0,255,0), 2) # green bounding box, 2 pixel width
    return regions, tmp_img

def get_region_of_contour(image, contour):
    x, y, w, h = contour
    if w < 50 or h < 50:
        return []
    region_proposal = image[y : (y + h), x : (x + w)]
    return region_proposal

def extract_object_proposals_from_region_proposals(region, base_name):
    """Processes main region with Canny + findContours, and saves object proposals in directory"""
    original = np.copy(region)
    edges = cv2.Canny(region, CANNY_SECOND_THRESHOLD_BOTTOM, CANNY_SECOND_THRESHOLD_UPPER)
    _ , contours, hierarchy = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    contours = list(map(
        lambda contour: cv2.boundingRect(contour)
    , contours))
    contours = sorted(contours, key = 
        lambda cnt: cnt[2] * cnt[3]
        # ensemble:: ((x,y,w,h), [hierarhy])
        # sort by area
    , reverse = True)

    # Saving main region - maybe this is a good proposal, too
    path = os.path.join(OBJECT_PROPOSALS_DIR, base_name + ".jpg")
    cv2.imwrite(path, original)

    i = 1
    for contour in contours:
        object_proposal = get_region_of_contour(original, contour)
        if len(object_proposal) == 0:
            continue

        image_name = base_name + "_" + str(i) + ".jpg"; i+=1
        path = os.path.join(OBJECT_PROPOSALS_DIR, image_name)

        cv2.imwrite(path, object_proposal)
    
# ======================================================================
# Likely, won"t be used. Too much constraint to view same-width, same-hierarchy level regions,
# may loose info on some input images
# ======================================================================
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

# ======================================================================
# Util
# ======================================================================
def show_img(image, title = "Sample title", wait = True):
    cv2.imshow(title, image)
    if wait:
        cv2.waitKey(0)
# ======================================================================

def extract_object_proposals(url):
    """Return list of absolute path to images: segmentation results / region proposals"""

    # Create object proposals' folder - here will be saved the extracted images
    if os.path.exists(OBJECT_PROPOSALS_DIR):
        shutil.rmtree(OBJECT_PROPOSALS_DIR)
    os.makedirs(OBJECT_PROPOSALS_DIR)

    img = cv2.imread(url, 1) # flag = 1 => "Return a 3-channel color image."
    #show_img(img, "Original image")
    
    # convert to grayscale
    img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    #show_img(img_gray, "Grayscale image")

    # blur with 3x3 kernel
    img_blured = cv2.blur(img_gray, (2, 2));
    #show_img(img_blured, "Blured")

    # Canny edge detection with lower-upper threshold: 100-200
    edges = cv2.Canny(img_blured, CANNY_FIRST_THRESHOLD_BOTTOM, CANNY_FIRST_THRESHOLD_UPPER)
    #show_img(edges, "Canny edges")

    # find contours
    _ , contours, hierarchy = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE) # first return value == same as input image
    main_regions, segmented_image = extract_main_regions(img, contours, hierarchy, True)
    #show_img(segmented_image, "Showing extracted main regions")
    
    print("Main regions found: " + str(len(main_regions)))
    i = 1
    for region in main_regions:
        extract_object_proposals_from_region_proposals(region, "proposal_" + str(i))
        i += 1

    file_names = sorted(os.listdir(OBJECT_PROPOSALS_DIR))
    abs_file_names = list(map(
        lambda file_name: os.path.join(OBJECT_PROPOSALS_DIR, file_name), file_names
    ))

    return abs_file_names
if __name__ == "__main__":
    
    # Extract object proposals
    extract_object_proposals("../assets/sample3.jpg")
