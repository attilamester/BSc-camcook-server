import cv2
import numpy as np
import os, shutil, sys
import logging

# Add project root to path to find sibling packages
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# from server import config
config={}
config['PROJECT_ROOT'] = '/usr/camcook'

OBJECT_PROPOSALS_DIR = os.path.join(config['PROJECT_ROOT'], "./segmentation/tmp_object_proposals")
CANNY_FIRST_THRESHOLD_BOTTOM,  CANNY_FIRST_THRESHOLD_UPPER  = 100, 200
CANNY_SECOND_THRESHOLD_BOTTOM, CANNY_SECOND_THRESHOLD_UPPER = 20, 25
BOUNDING_RECT_MIN_WIDTH,       BOUND_RECT_MIN_HEIGHT = 50, 50

# ======================================================================
# Notes:
# ======================================================================
# ret, thresh = cv2.threshold(im, 100, 255, 0)
# Curve: is a continuous set of same intensity pixels on the image
# Contour: is a numpy array of points, bounding some curve on the image -> is applied on binary images: black-white

# ======================================================================
def draw_bounding_rect_on(url, boundingrect_label_list, draw_label_too = False):
    """
    Draws bounding rects of specified rect. indexes on image of url.

    Arguments:
        url                                              -- abs path, image to draw on
        boundingrect_label_list  [((x, y ,w, h), label)] --
    
    Returns:
        cv2.image
    """
    image      = cv2.imread(url, 1)
    return_img = np.copy(image)

    # =============
    # Draw label on bound box
    # =============
    font       = cv2.FONT_HERSHEY_SIMPLEX
    fontScale  = 0.5
    fontColor  = (0,0,255)
    lineType   = 2

    for item in boundingrect_label_list:
        x, y, w, h = item[0]
        cv2.rectangle(return_img, (x,y), (x+w,y+h), (0, 0, 255), 2) # red box, 2px width
        
        if draw_label_too:
            cv2.putText(return_img, item[1], (x, y), font, fontScale, fontColor, lineType)
    
    return return_img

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
    
    Arguments:
        - image       cv2.image                       -- 
        - contours    [cv2.contour]                   -- result of cv2.findContours
        - hierarchy   [cv2.hierarchy]                 -- result of cv2.findContours
    
    Keyword Arguments:
        - draw        bool                            -- Draw extracted regions to a cloned image (default: {False})
    
    Returns:
        - [(region, bounding_rect)]                   -- list of extracted regions - their bounding rects
        - cv2.image                                   -- image with drawn regions
    """

    if draw:
        tmp_img = np.copy(image)
    else:
        tmp_img = image

    # Create contour-bounding-rect-object list: [(x, y, w, h), ...]
    bounding_rects = list(map(
        lambda contour: cv2.boundingRect(contour)
    , contours))

    # Sort contours by size of their bounding rect: widest the first 
    # !! with reference to hierarchy list !!
    hierarchy = hierarchy[0].tolist() # originally, it"s a numpy matrix
    zipped = zip(bounding_rects, hierarchy)
    zipped = sorted(zipped, key = 
        lambda ensemble: ensemble[0][2]
        # ensemble:: ((x,y,w,h), [hierarhy])
        # width is 3rd. element in contour
    , reverse = True)
    BOUNDING_RECTS, HIERARCHY = zip(*zipped)
    
    region_boundingrect_list = []    # List of Tuple of: [(sub-image extracted from original, corresponding (x,y,w,h)-bounding rect. of a region)]
    
    # iterate through contours, biggest the first
    for bounding_rect, hierarchy in zip(BOUNDING_RECTS, HIERARCHY):
        region = get_content_of_bounding_rect(image, bounding_rect)
        if len(region) == 0:
            continue
        region_boundingrect_list.append((region, bounding_rect))
        
        # children = get_children_of_contour(CONTOURS, HIERARCHY, hierarchy)
        # print("Children: " + str(len(children)))
        # childNo = 1
        # for ch in children:
        #     cnt = ch[0]
        #     region = get_content_of_bounding_rect(image, cnt)
        #     show_img(region, "Child region " + str(childNo))
        #     childNo += 1
        if draw:
            x, y, w, h = bounding_rect
            cv2.rectangle(tmp_img, (x,y), (x+w,y+h), (0,255,0), 2) # green bounding box, 2 pixel width
    return region_boundingrect_list, tmp_img

def get_content_of_bounding_rect(image, bounding_rect):
    x, y, w, h = bounding_rect
    if w < BOUNDING_RECT_MIN_WIDTH or h < BOUND_RECT_MIN_HEIGHT:
        return []
    region_proposal = image[y : (y + h), x : (x + w)]
    return region_proposal

def extract_object_proposals_from_region_proposals(region_boundingrect, base_name):
    """
    Processes main region with Canny + findContours, and saves object proposals in directory

    Arguments:
        - region_boundingrect 
                       (cv2.image, contour-bounding-box)  -- one of the list of output from: extract_main_regions
        - base_name      string                           -- output file name without ext., ex. proposal
    
    Returns:
        - (file_name, bounding_rect)                      -- file_name: file under OBJECT_PROPOSALS_DIR
                                                          -- bounding_rect: the box which represents the file, 
                                                             in order to draw bounding box on original image
    """
    main_region       = region_boundingrect[0]
    main_boundingrect = region_boundingrect[1]

    original_img = np.copy(main_region)

    # Grayscale it
    img_gray = cv2.cvtColor(main_region, cv2.COLOR_BGR2GRAY)

    # # blur with 3x3 kernel
    # img_blured = cv2.blur(img_gray, (2, 2));
    
    # Canny
    # Thank You:
    # https://stackoverflow.com/questions/41893029/opencv-canny-edge-detection-not-working-properly
    # lower, upper = CANNY_SECOND_THRESHOLD_BOTTOM, CANNY_SECOND_THRESHOLD_UPPER
    avg = np.median(img_gray)
    sigma = 0.33
    lower = int(max(0, (1.0 - sigma) * avg))
    upper = int(min(255, (1.0 + sigma) * avg))
    print ("--", base_name, "grayscale image avg: ", avg, " thresholds: ", lower, upper)
    edges = cv2.Canny(img_gray, lower, upper)

    # Save Canny result
    cv2.imwrite(os.path.join(OBJECT_PROPOSALS_DIR, base_name + "_canny_edges.png"), edges)

    # Find contours of edges
    _ , contours, hierarchy = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

    bounding_rects = list(map(
        lambda contour: cv2.boundingRect(contour)
    , contours))
    # bounding_rects = sorted(bounding_rects, key = 
    #     lambda cnt: cnt[2] * cnt[3]
    #     # ensemble:: ((x,y,w,h), [hierarhy])
    #     # sort by areas
    # , reverse = True)

    file_boundingrect_list = []

    # Saving main region - maybe this is a good proposal, too
    path = os.path.join(OBJECT_PROPOSALS_DIR, base_name + ".jpg")
    cv2.imwrite(path, original_img)
    file_boundingrect_list.append((base_name + ".jpg", main_boundingrect))
    

    i = 1
    for rect in bounding_rects:
        object_proposal = get_content_of_bounding_rect(original_img, rect)
        if len(object_proposal) == 0:
            continue

        image_name = base_name + "_" + str(i) + ".jpg"; i+=1
        path = os.path.join(OBJECT_PROPOSALS_DIR, image_name)

        cv2.imwrite(path, object_proposal)

        file_boundingrect_list.append((image_name, 
            (
                rect[0] + main_boundingrect[0],     # rect[0] - x offset relative to main_region, but not to original input photo
                rect[1] + main_boundingrect[1],     # So, need to add x, y offsets of main_region relative to original input photo
                rect[2],                            # w and h remain the one of rect
                rect[3]
            )
        ))

        # Draw bounding box on region
        x, y, w, h = rect
        cv2.rectangle(main_region, (x, y), (x + w, y + h), (0, 0, 255), 2)

    # Save bounding boxes of contours
    cv2.imwrite(os.path.join(OBJECT_PROPOSALS_DIR, base_name + "_canny_contours.png"), main_region)

    return file_boundingrect_list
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

def extract_object_proposals(url, shelfOffsets):
    """    
    Arguments:
        url             -- image to process
    
    Returns:
        dir, [(file_name), (x, y, w, h)] -- output directory, with (file name - bounding rect.) pairs
    """


    # Create object proposals' folder - here will be saved the extracted images
    if os.path.exists(OBJECT_PROPOSALS_DIR):
        shutil.rmtree(OBJECT_PROPOSALS_DIR)
    os.makedirs(OBJECT_PROPOSALS_DIR)

    img = cv2.imread(url, 1) # flag = 1 => "Return a 3-channel color image."
    #show_img(img, "Original image")
    
    # # convert to grayscale
    # img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # #show_img(img_gray, "Grayscale image")

    # # blur with 3x3 kernel
    # img_blured = cv2.blur(img_gray, (2, 2));
    # # show_img(img_blured, "Blured")
    # cv2.imwrite(os.path.join(OBJECT_PROPOSALS_DIR, "segmentation_blured.png"), img_blured)

    # ================================
    # Cut image by shelf offset values
    # ================================
    img_height, img_width = img.shape[:2]
    main_region_boundingrect_list = []
    print ("Height:", img_height)
    if len(shelfOffsets) > 0:
        # shelfOffsets = list(map(lambda off: int(off), shelfOffsets))
        shelfOffsets = [0] + shelfOffsets + [img_height]

        for i in range(len(shelfOffsets) - 1):
            print ("Extracting shelf: ")
            bounding_rect = (0, shelfOffsets[i], img_width, shelfOffsets[i+1] - shelfOffsets[i])
            print (bounding_rect)

            region = get_content_of_bounding_rect(img, bounding_rect)
            if len(region) == 0:
                continue

            main_region_boundingrect_list.append([region, bounding_rect])
    else:
        bounding_rect = (0, 0, img_width, img_height)
        
        main_region_boundingrect_list.append([
            get_content_of_bounding_rect(img, bounding_rect),
            bounding_rect
        ])
    # ================================

    # # Canny edge detection with lower-upper threshold: 100-200
    # edges = cv2.Canny(img_blured, CANNY_FIRST_THRESHOLD_BOTTOM, CANNY_FIRST_THRESHOLD_UPPER)
    # # show_img(edges, "Canny edges")
    # cv2.imwrite(os.path.join(OBJECT_PROPOSALS_DIR, "segmentation_edges.png"), edges)

    # # find contours
    # _ , contours, hierarchy = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE) # first return value == same as input image
    # main_region_boundingrect_list, segmented_image = extract_main_regions(img, contours, hierarchy, True)
    # # show_img(segmented_image, "Showing extracted main regions")
    # cv2.imwrite(os.path.join(OBJECT_PROPOSALS_DIR, "segmentation_boxes.png"), segmented_image)
    
    # print("Main regions found: " + str(len(main_region_boundingrect_list)))

    file_boundingrect_list = []

    i = 1
    for region_boundingrect in main_region_boundingrect_list:
        file_boundingrect_list.extend(
            extract_object_proposals_from_region_proposals(region_boundingrect, "proposal_" + str(i))
        )
        i += 1

    return OBJECT_PROPOSALS_DIR, file_boundingrect_list
if __name__ == "__main__":
    
    # Extract object proposals
    extract_object_proposals("../assets/sample3.jpg")
