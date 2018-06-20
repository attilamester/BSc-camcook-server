# CamCook server usage

* Build docker image: 
```bash
docker build -t camcook-1 .
```
* Run docker container based on our image:
```bash
docker run -p 5000:5000 camcook-1
```