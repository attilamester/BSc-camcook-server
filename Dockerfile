FROM tensorflow/tensorflow 
 
RUN mkdir -p /usr/camcook 
 
# Copy `server` 
WORKDIR /usr/camcook 
RUN touch __init__.py 
RUN mkdir server 
COPY server/* ./server/ 
 
# Copy `segmentation` 
RUN mkdir segmentation 
WORKDIR /usr/camcook/segmentation 
RUN touch __init__.py 
COPY segmentation/segmentation.py . 
 
# Copy `classification` 
WORKDIR /usr/camcook 
RUN mkdir classification 
WORKDIR /usr/camcook/classification 
RUN touch __init__.py 
COPY classification/classification.py . 
COPY classification/label_image.py . 
COPY classification/tmp/output_graphs/*_8.pb ./tmp/output_graphs/ 
COPY classification/tmp/output_graphs/*_8.txt ./tmp/output_graphs/ 
 
# Copy `recipe` 
WORKDIR /usr/camcook 
RUN mkdir recipe 
COPY recipe/* ./recipe/ 
 
 
 
RUN mkdir upload 
 
# `requirements` 
COPY requirements_docker.txt . 
 
RUN pip install -r requirements_docker.txt 
RUN apt-get update && apt-get install -y libopencv-dev python-opencv 
EXPOSE 5000 
WORKDIR /usr/camcook/server 
CMD ["python", "server.py"] 