#!/bin/bash

IMAGE_DIR="../webscraping/data"

python retrain.py \
    --image_dir=$IMAGE_DIR  \
    --architecture=mobilenet_1.0_224 \
    --learning_rate=0.0001 \
    --testing_percentage=20 \
    --validation_percentage=20 \
    --random_brightness=30 \
    --how_many_training_steps=50 \
    --test_batch_size=1 \
    --validation_batch_size=1 \
    --train_batch_size=1