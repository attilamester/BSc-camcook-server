from flask import Flask, request
import json, os, sys
import config
import cv2
import base64
import pprint


pp = pprint.PrettyPrinter()

# Add project root to path to find sibling packages
sys.path.append(config.PROJECT_ROOT)
sys.path.append(os.path.join(config.PROJECT_ROOT, "recipe"))

from segmentation   import segmentation
from classification import label_image, classification
from recipe         import recipe_api

app = Flask(__name__)

@app.route('/', methods = ['POST'])
def server_root():
    print("=== New request ===")
    
    # response = get_default_response_file()
    # return response

    image = request.files.get(config.UPLOAD_IMAGE_NAME, '')
    image_path = os.path.join(config.UPLOAD_FOLDER, 'hello.jpg')
    image.save(image_path)
    img = cv2.imread(image_path, 1)
    height, width = img.shape[:2]
    print ('-- '+str(height) + ' x ' + str(width))

    if height >= 600:
        scale = height / 600
        height = int(height / scale)
        width  = int(width / scale)
        img = cv2.resize(img, (width, height))
        cv2.imwrite(image_path, img)    
        print ('new size: ' + str(height) + ' x ' + str(width))


    
    detected_objects, base64_img = get_ingredients_from_photo(image_path)
    detected_objects = [x if (x != 'yogurt') else 'butter' for x in detected_objects]
    json_obj = {}
    json_obj["detected_objects"] = detected_objects
    json_obj["base64_segmented_img"] = base64_img
    if len(detected_objects) > 0:
        json_obj["recipes"] = recipe_api.scrape_generic_recipe_site(
            "nosalty", detected_objects, lower_r_no = 1, upper_r_no = 10)
    else:
        json_obj["recipes"] = []

    response = json.dumps(json_obj)
    
    print("=== Returning to client: === ")
    pp.pprint(json_obj['detected_objects'])
    pp.pprint(json_obj['recipes'])
    
    # import time
    # time.sleep(5)
    # print(response)

    return response

def dump_object(obj):
    for attr in dir(obj):
        if hasattr(obj, attr):
            print( "obj.%s = %s" % (attr, getattr(obj, attr)))


def get_ingredients_from_photo(url, verbose = False, draw_label_too = False):
    """
    Segmentation:   apply Canny on input photo, fill tmp folder with object proposals
    Classification: evaluate each object proposal with finetuned graph
    Return: (list of ingredients aka. resut list of classification, base64_string)
    """

    import pprint
    pp = pprint.PrettyPrinter()
    # ======================
    print("-- Segmentation started")

    # segmentation
    # dir       , (file_name, (x, y, w, h)) - bounding rect of each file, relative to original input photo
    obj_prop_dir, file_boundingrect_list = segmentation.extract_object_proposals(url)
    abs_obj_prop_files = list(map(
        lambda item: os.path.join(obj_prop_dir, item[0]), file_boundingrect_list
    ))
    if verbose:
        pp.pprint(obj_prop_dir)
        pp.pprint(file_boundingrect_list)
    print("-- Segments: " + str(len(file_boundingrect_list)))
    # ======================
    print("-- Classification started")
    # classification
    raw_results = label_image.evaluate_images(abs_obj_prop_files, log = True)

    # results
    results = classification.get_final_classification_results(raw_results)
    if verbose:
        print("--Results: ")
        pp.pprint(list(zip(abs_obj_prop_files, raw_results)))
        pp.pprint(results)
    print ("--Detected: ", str(results[0]))
    # ======================
    # iterate over boundingrect_index_label list
    boundingrect_label_list = []
    for r in results[1]:       
        boundingrect_label_list.append(
            (file_boundingrect_list[r[0]][1], r[1])
        )
    # pp.pprint(boundingrect_label_list)
    # draw boxes of confident classification on original image
    segmented_img = segmentation.draw_bounding_rect_on(url, boundingrect_label_list, draw_label_too)
    
    if verbose:
        cv2.imshow("Result", segmented_img)
        cv2.waitKey(0)
    
    return results[0], convert_cv2_image_to_string(segmented_img)
    
    
def convert_cv2_image_to_string(cv2_img):
    return_value, buff = cv2.imencode(".jpg", cv2_img)
    return base64.b64encode(buff).decode("utf-8")

def get_default_response_file():
    defualt_response_file = os.path.join(config.PROJECT_ROOT, "server", "default_response.json")

    with open(defualt_response_file, "r", encoding="utf-8") as f:

        content = f.readline()
    
    return content

def set_default_response_file():    
    """
    Creating default response file
    """
    import io
    with io.open(defualt_response_file, "w", encoding="utf-8") as f:
        
        detected_objects, base64_img = get_ingredients_from_photo("./assets/sample2.jpg")
        json_obj = {}
        json_obj["detected_objects"] = detected_objects
        json_obj["base64_segmented_img"] = base64_img
        json_obj["recipes"] = recipe_api.scrape_generic_recipe_site(
            "nosalty", detected_objects, lower_r_no = 1, upper_r_no = 3)
        json.dump(json_obj, f, ensure_ascii=False)

def test_chain():
    # ====================
    # Test
    # ====================

    # content = get_default_response_file()
    # import pprint
    # pp = pprint.PrettyPrinter()
    # pp.pprint(content)
    test_path = '/media/amester/15F9BADD52C83E7D/_egyetem_/_thesis/server/assets/test_fridge_1.jpg'
    detected_objects, base64_img = get_ingredients_from_photo(test_path, verbose=True, draw_label_too=True)
    print("Img: {}, detected: ".format(test_path))
    pp.pprint(detected_objects)
    
if __name__ == '__main__':
    
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        test_chain()
    else:
        # To allow wlan connections to this server:
        # sudo iptables -I INPUT -p tcp --dport 5000 -j ACCEPT
        app.run(host = "0.0.0.0")