from flask import Flask, request
import json, os, sys
import config
import cv2
import base64

# Add project root to path to find sibling packages
sys.path.append(config.PROJECT_ROOT)
sys.path.append(os.path.join(config.PROJECT_ROOT, "recipe"))

from segmentation   import segmentation
from classification import label_image, classification
from recipe         import recipe_api

app = Flask(__name__)

@app.route('/', methods = ['POST'])
def server_root():
    print("=========== New request ===========")
    
    image = request.files.get(config.UPLOAD_IMAGE_NAME, '')
    # import ipdb; ipdb.set_trace()
    # dump_object(image)
    image.save(os.path.join(config.UPLOAD_FOLDER, 'hello.jpg'))


    # return get_ingredients_from_photo('./assets/sample2.jpg')
    # return 'Sample Flask server answer'  
    content = get_default_response_file()
    print("=== Returning to client: === ")
    import time
    time.sleep(5)
    # print(content)
    return content

def dump_object(obj):
    for attr in dir(obj):
        if hasattr(obj, attr):
            print( "obj.%s = %s" % (attr, getattr(obj, attr)))


def get_ingredients_from_photo(url):
    """
    Segmentation:   apply Canny on input photo, fill tmp folder with object proposals
    Classification: evaluate each object proposal with finetuned graph
    Return: list of ingredients aka. resut list of classification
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
    # pp.pprint(obj_prop_dir)
    # pp.pprint(file_boundingrect_list)
    
    # ======================
    print("-- Classification started")
    # classification
    raw_results = label_image.evaluate_images(abs_obj_prop_files, log = False)

    # results
    results = classification.get_final_classification_results(raw_results)
    # pp.pprint(results)

    # ======================
    # iterate over boundingrect_index_label list
    boundingrect_label_list = []
    for r in results[1]:       
        boundingrect_label_list.append(
            (file_boundingrect_list[r[0]][1], r[1])
        )
    # pp.pprint(boundingrect_label_list)
    # draw boxes of confident classification on original image
    segmented_img = segmentation.draw_bounding_rect_on(url, boundingrect_label_list)
    
    # cv2.imshow("Result", segmented_img)
    # cv2.waitKey(0)
    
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

if __name__ == '__main__':
    # To allow wlan connections to this server:
    # sudo iptables -I INPUT -p tcp --dport 5000 -j ACCEPT
    app.run(host = "0.0.0.0")

    # content = get_default_response_file()
    # import pprint
    # pp = pprint.PrettyPrinter()
    # pp.pprint(content)

    
    