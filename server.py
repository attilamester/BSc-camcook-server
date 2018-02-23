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


if __name__ == '__main__':
   app.run("localhost", debug = True)