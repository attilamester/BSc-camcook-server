#!/bin/bash

CLASSIFICATION_ROOT="/media/amester/15F9BADD52C83E7D/_egyetem_/_thesis/server/classification"
#FROZEN=$CLASSIFICATION_ROOT"/tmp/imagenet/mobilenet_v1_1.0_224_frozen.pb"
FROZEN=$CLASSIFICATION_ROOT"/tmp/output_graph.pb"
LABELS=$CLASSIFICATION_ROOT"/tmp/output_labels.txt"
TEST_IMAGE="./test_images/milk_1.jpg"

python3 tensorflow/tensorflow/examples/label_image/label_image.py \
  --image=$TEST_IMAGE \
  --graph=$FROZEN \
  --labels=$LABELS \
  --input_width=224 \
  --input_height=224 \
  --input_mean=128 \
  --input_std=128 \
  --input_layer=input \
  --output_layer=final_result
  
#--output_layer=MobilenetV1/Predictions/Reshape_1  
# import/MobilenetV1/Predictions/Reshape/shape
# import/MobilenetV1/Predictions/Reshape
# import/MobilenetV1/Predictions/Softmax
# import/MobilenetV1/Predictions/Shape
# import/MobilenetV1/Predictions/Reshape_1
