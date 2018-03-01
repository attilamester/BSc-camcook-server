#!/bin/bash

FROZEN="/tmp/imagenet/mobilenet_v1_1.0_224_frozen.pb"
LABELS="/tmp/output_labels.txt"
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
  --output_layer=MobilenetV1/Predictions/Reshape_1  
  #--output_layer=final_result