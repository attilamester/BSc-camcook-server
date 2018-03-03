from flask import Flask, request
import json
import os
import config

app = Flask(__name__)

@app.route('/', methods = ['POST'])
def server_root():
    print("=========== New request ===========")
    
    image = request.files.get(config.UPLOAD_IMAGE_NAME, '')
    # import ipdb; ipdb.set_trace()
    dump_object(image)
    image.save(os.path.join(config.UPLOAD_FOLDER, 'hello.jpg'))

    return 'Sample Flask server answer'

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
    # segmentation
    import segmentation.segmentation as Segmentation
    tmp_folder = Segmentation.extract_object_proposals(url)
    object_proposals = os.listdir(tmp_folder)
    object_proposals = list(map(
        lambda file_name: os.path.join(tmp_folder, file_name), object_proposals
    ))
    
    # classification
    import classification.label_image as Classification
    results = Classification.evaluate_images(object_proposals)

    # results
    results = list(set(results))
    print("The following objects were detected:")
    print(results)        

if __name__ == '__main__':
   #app.run("localhost", debug = True)
   get_ingredients_from_photo('./assets/sample2.jpg')