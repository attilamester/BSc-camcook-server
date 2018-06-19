#!/bin/bash

# training step = 1 gradient update
# epoch = 1 full iteration over entire dataset

IMAGE_DIR="/media/amester/15F9BADD52C83E7D/_egyetem_/_thesis/server/webscraping/data"

python retrain.py \
    --image_dir=$IMAGE_DIR  \
    --architecture=mobilenet_1.0_224 \
    --intermediate_store_frequency=500 \
    --eval_step_interval=100 \
    --how_many_training_steps=3500 \
    --learning_rate=0.001 \
    --testing_percentage=20 \
    --validation_percentage=20 \
    --random_brightness=2 \
    --random_crop=2 \
    --random_scale=2 \
    --train_batch_size=8 \
    --validation_batch_size=-1 \
    --print_misclassified_test_images
    