# CamCook server usage

* Build docker image: 
```bash
docker build -t camcook-1 .
```
* Run docker container based on our image:
```bash
docker run -p 5000:5000 camcook-1
```

* Your android device and the server must be in same LAN:
    * get the server device's ip address by running ```ifconfig```
    * on android device, in Settings menu, set the server ip accordingly
    * append the port number, too: ```5000```

* If the server device does not accept requests on this port, run:
```bash
sudo iptables -I INPUT -p tcp --dport 5000 -j ACCEPT
```