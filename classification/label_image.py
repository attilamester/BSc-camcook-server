# Copyright 2017 The TensorFlow Authors. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# ==============================================================================

from __future__ import absolute_import
from __future__ import division
from __future__ import print_function

import argparse, os, sys

import numpy as np
import tensorflow as tf

# ==============================================================================
# My Constants
# ==============================================================================
# Add project root to path to find sibling packages
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# from server import config

config={}
config['PROJECT_ROOT'] = '/usr/camcook'

FROZEN_GRAPH_FILE = os.path.join(config['PROJECT_ROOT'], "./classification/tmp/output_graphs/output_graph_06_16_8.pb")
LABEL_FILE        = os.path.join(config['PROJECT_ROOT'], "./classification/tmp/output_graphs/output_labels_06_16_8.txt")
CLASS_COUNT       = 4
INPUT_HEIGHT      = 224
INPUT_WIDTH       = 224
INPUT_MEAN        = 0
INPUT_STD         = 255
INPUT_LAYER       = "input"
OUTPUT_LAYER      = "final_result"

# ==============================================================================
# Disable tf logs under level 3 : Error
os.environ['TF_CPP_MIN_LOG_LEVEL']='3'

# ==============================================================================
def load_graph(model_file):
  graph = tf.Graph()
  graph_def = tf.GraphDef()

  with open(model_file, "rb") as f:
    graph_def.ParseFromString(f.read())
  with graph.as_default():
    tf.import_graph_def(graph_def)

  return graph


def read_tensor_from_image_file(file_name,
                                input_height=299,
                                input_width=299,
                                input_mean=0,
                                input_std=255):
  input_name = "file_reader"
  output_name = "normalized"
  file_reader = tf.read_file(file_name, input_name)
  if file_name.endswith(".png"):
    image_reader = tf.image.decode_png(
        file_reader, channels=3, name="png_reader")
  elif file_name.endswith(".gif"):
    image_reader = tf.squeeze(
        tf.image.decode_gif(file_reader, name="gif_reader"))
  elif file_name.endswith(".bmp"):
    image_reader = tf.image.decode_bmp(file_reader, name="bmp_reader")
  else:
    image_reader = tf.image.decode_jpeg(
        file_reader, channels=3, name="jpeg_reader")
  float_caster = tf.cast(image_reader, tf.float32)
  dims_expander = tf.expand_dims(float_caster, 0)
  resized = tf.image.resize_bilinear(dims_expander, [input_height, input_width])
  normalized = tf.divide(tf.subtract(resized, [input_mean]), [input_std])
  sess = tf.Session()
  result = sess.run(normalized)

  return result


def load_labels(label_file):
  label = []
  proto_as_ascii_lines = tf.gfile.GFile(label_file).readlines()
  for l in proto_as_ascii_lines:
    label.append(l.rstrip())
  return label

# ==============================================================================
# Ealuate more images with one graph loading, return list of: highest-prob. label / input image
# ==============================================================================
def evaluate_images(image_url_list, log = False):
      
  result = []

  graph = load_graph(FROZEN_GRAPH_FILE)
  labels = load_labels(LABEL_FILE)

  # get operations
  input_name = "import/" + INPUT_LAYER
  output_name = "import/" + OUTPUT_LAYER
  input_operation = graph.get_operation_by_name(input_name)
  output_operation = graph.get_operation_by_name(output_name)

  # load images tensors into list
  image_tensors = []
  for image_url in image_url_list:
    t = read_tensor_from_image_file(
      image_url,
      input_height = INPUT_HEIGHT,
      input_width  = INPUT_WIDTH,
      input_mean   = INPUT_MEAN,
      input_std    = INPUT_STD)
    image_tensors.append(t)

  # evaluate all images within one session call
  with tf.Session(graph=graph) as sess:
    k=0
    for tensor in image_tensors:
      results = sess.run(output_operation.outputs[0], {
          input_operation.outputs[0]: tensor
      })
      
      # now, result is an array of 0-1 values [...], with accordance to order in LABELS_FILE
      results = np.squeeze(results)

      top_k = results.argsort()[-CLASS_COUNT:][::-1]
      if log:
        print(image_url_list[k]);
        
        for i in top_k:
          print(labels[i], results[i])

      # Save probs. of all classes / file
      probs = {}
      for i in top_k:
            probs[labels[i]] = results[i]

      result.append({
        "file_index": k,
        "probs": probs
      })
      
      k += 1
  return result
# ==============================================================================
def test_label():
      
  from pathlib import Path
  import pprint
  
  pp = pprint.PrettyPrinter()

  pathlist = Path('./test_images').glob("**/*")
  pathlist = list(map(lambda item: str(item), pathlist))

  results = evaluate_images(pathlist)
  pp.pprint(list(zip(pathlist, results)))

# ==============================================================================
if __name__ == "__main__":
  
  test_label()