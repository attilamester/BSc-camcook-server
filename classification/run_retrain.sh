#!/bin/bash

# training step = 1 gradient update
# epoch = 1 full iteration over entire dataset

IMAGE_DIR="../webscraping/data"
OUTPUT_GRAPH="./tmp/output_graph.pb"

python retrain.py \
    --image_dir=$IMAGE_DIR  \
    --output_graph=$OUTPUT_GRAPH \
    --architecture=mobilenet_1.0_224 \
    
    --learning_rate=0.001 \
    --how_many_training_steps=100 \

    --testing_percentage=10 \
    --validation_percentage=10 \
    
    --random_brightness=30 \
    
   
    --train_batch_size=8 \
    --test_batch_size=1 \
    --validation_batch_size=-1 \
    