# booster K1 for ROS2

> 이 프로젝트는 [탑로보틱스](https://toprobotics.co.kr/) 와 [한국it교육원](https://www.hkit.kr/)이 함께합니다  
<img src="images/toprobotics.png" width="200"> <img src="images/hkit.png" width="200">  


> 사용한 휴머노이드 로봇은 부스터로보틱스의 K1입니다 [booster_K1](https://www.booster.tech/)  
> 기존 공식 [git](https://github.com/BoosterRobotics/booster_robotics_sdk_ros2) 계정에 있는 코드를 리팩토링 및 상세 가이드를 덧붙혔습니다
> 해당 리포지토리는 첨부한 [링크](https://github.com/BoosterRobotics/booster_robotics_sdk)에 있는 sdk가 설치가 된 상황을 가정하고 있습니다  

## 반드시 sdk를 먼저 설치해주세요 [https://github.com/BoosterRobotics/booster_robotics_sdk](https://github.com/BoosterRobotics/booster_robotics_sdk)

**Version:** v5  
**Last Updated:** 2026.12.11  
**Author:** 박승휘

---

## ✅ 휴머노이드 로봇의 ROS2 연동(FastDDS 설정)

- 기존 공식 사이트에는 해당 설정에 대한 가이드가 없어 공식 git 계정에서 받은 걸로 바로 빌드하시면 안됩니다
- ~공식도 어떻게 연결하는지 잘 모르는 거 같다~

<img src="images/jockto.jpg" width="250">

<img src="images/molu.png" width="250">

- 먼저 FastDDS를 설치합니다

```bash
sudo apt update
sudo apt install ros-humble-rmw-fastrtps-cpp
```

로봇 내부에 fastdds_profile.xml 을 PC로 복사하여 해당 값을 고칩니다

```bash
#서버에서 실행하는 명령어입니다
scp booster@<ROBOT_IP>:/opt/booster/BoosterRos2/fastdds_profile.xml ~/fastdds_profile.xml
```

현재 이더넷 IP 주소는 다음 명령어로 확인할 수 있습니다.

```bash
ip addr
```

`fastdds_profile.xml`의 다음 부분을 수정합니다.

```xml
<interfaceWhiteList>
    <address>127.0.0.1</address>
    <address><PC_NETWORK_IP></address>
</interfaceWhiteList>
```

예를 들어 현재 PC의 이더넷 IP가 `192.168.0.10`인 경우:

```xml
<interfaceWhiteList>
    <address>127.0.0.1</address>
    <address>192.168.0.10</address>
</interfaceWhiteList>
```

> `<PC_NETWORK_IP>`에는 로봇과 통신하는 PC의 이더넷 인터페이스에 할당된 실제 IP 주소를 입력합니다.

- 또한 사용하시는 휴머노이드의 fastdds_profile.xml과 같은 폴더에 있는 fastdds_profile_udp_only.xml 에는 현재 로봇의 ssh ip를 추가하여 수정합니다
- 다른 경로에 있는 DDS xml도 수정해야 하므로 

```bash
sudo nano /opt/booster/BoosterRos2/fastdds_profile.xml
```

```bash
sudo nano /opt/booster/BoosterRos2/fastdds_profile_udp_only.xml
```

```bash
sudo nano /opt/booster/config/dds_configs/single-board_configs/fastdds_profile_udp_only.xml
```

```bash
sudo nano /opt/booster/config/dds_configs/single-board_configs/fastdds_profile.xml
```

| 경로 | 주 용도 |
|--------|-------------|
| **/opt/booster/BoosterRos2/fastdds_profile.xml**  
**/opt/booster/BoosterRos2/fastdds_profile_udp_only.xml** | Booster Agent / 일반 ROS2 환경 |
| **/opt/booster/config/dds_configs/single-board_configs/fastdds_profile_udp_only.xml** | Motion / RPC / Audio 계열 |
| **/opt/booster/config/dds_configs/single-board_configs/fastdds_profile.xml** | Camera / Video / YOLO / Lui 계열 |


- 위 경로에 있는 xml은 모두 로봇 IP를 넣어 DDS를 맞춰 줍니다

```xml
<interfaceWhiteList>
    <address>127.0.0.1</address>
    <address>192.168.127.101</address> 
    <address><ROBOT_NETWORK_IP></address>
</interfaceWhiteList>
```

> `<ROBOT_NETWORK_IP>`에는 로봇 ssh ip 주소를 넣어줍니다.

- 이후 로봇은 재부팅하여 해당 xml을 적용해주시고

- PC에서는 해당 터미널에 xml 설정적용과 FastDDS 설정을 하신 후 해당 git의 코드를 이용하시기 바랍니다
- (혹시 모르니 토픽이나 노드는 조회해보시길 바랍니다)
- 해당 DDS를 적용해도 PC에 잡히지 않는 노드와 토픽은 다른 DDS 설정입니다 본 프로젝트의 가이드는 부스터로보틱스에서 제공하는 SDK를 기준으로 개발하여 수정했습니다

```bash
export FASTRTPS_DEFAULT_PROFILES_FILE=$HOME/fastdds_profile.xml
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
unset ROS_LOCALHOST_ONLY

ros2 daemon stop
pkill -f _ros2_daemon
```

- 이후에 빌드 후 실행하시면 됩니다

```bash
#인터페이스 패키지는 반드시 symlink 빌드
cd boosterk1_ws
colcon build --symlink-install --packages-select booster_interface
source install/setup.bash
```
## 휴머노이드 로봇의 모드 변경  

- 원격으로 로봇의 모드를 변경하는 서비스 콜입니다

```bash
#stand
ros2 service call /booster_rpc_service booster_interface/srv/RpcService \
"{msg: {api_id: 2000, body: '{\"mode\":1}'}}"
```

```bash
#walk
ros2 service call /booster_rpc_service booster_interface/srv/RpcService \
"{msg: {api_id: 2000, body: '{\"mode\":2}'}}"
```



- 인터페이스는 symlink 빌드를 해야 해당 인터페이스 사양에 맞게 로봇을 부위별로 움직이는 것이 가능합니다
- 이후 다른 패키지는 colcon build 를 하시면 됩니다
- 하지만 여러분의 시간을 위해 colcon build --packages-select <패키지 명> 으로 필요 패키지만 빌드하는걸 추천드립니다

- 예

```bash
colcon build --packages-select example_package
```
- 움직이는 서비스 콜 명령어

```bash
#전진
ros2 service call /booster_rpc_service \
booster_interface/srv/RpcService \
"{msg: {api_id: 2001, body: '{\"vx\":0.1,\"vy\":0.0,\"vyaw\":0.0}'}}"
```

```bash
#후진
ros2 service call /booster_rpc_service \
booster_interface/srv/RpcService \
"{msg: {api_id: 2001, body: '{\"vx\":-0.1,\"vy\":0.0,\"vyaw\":0.0}'}}"
```

```bash
#왼쪽으로 이동
ros2 service call /booster_rpc_service \
booster_interface/srv/RpcService \
"{msg: {api_id: 2001, body: '{\"vx\":0.0,\"vy\":0.1,\"vyaw\":0.0}'}}"
```

```bash
#오른쪽으로 이동
ros2 service call /booster_rpc_service \
booster_interface/srv/RpcService \
"{msg: {api_id: 2001, body: '{\"vx\":0.0,\"vy\":-0.1,\"vyaw\":0.0}'}}"
```

```bash
#반시계 방향
ros2 service call /booster_rpc_service \
booster_interface/srv/RpcService \
"{msg: {api_id: 2001, body: '{\"vx\":0.0,\"vy\":0.0,\"vyaw\":0.2}'}}"
```

```bash
#시계 방향
ros2 service call /booster_rpc_service \
booster_interface/srv/RpcService \
"{msg: {api_id: 2001, body: '{\"vx\":0.0,\"vy\":0.0,\"vyaw\":-0.2}'}}"
```

```bash
#정지
ros2 service call /booster_rpc_service \
booster_interface/srv/RpcService \
"{msg: {api_id: 2001, body: '{\"vx\":0.0,\"vy\":0.0,\"vyaw\":0.0}'}}"
```

```bash
#왼쪽 보기
ros2 service call /booster_rpc_service \
booster_interface/srv/RpcService \
"{msg: {api_id: 2004, body: '{\"pitch\":0.0,\"yaw\":0.3}'}}"
```

```bash
#정면 보기
ros2 service call /booster_rpc_service \
booster_interface/srv/RpcService \
"{msg: {api_id: 2004, body: '{\"pitch\":0.0,\"yaw\":0.0}'}}"
```

```bash
#오른쪽 보기
ros2 service call /booster_rpc_service \
booster_interface/srv/RpcService \
"{msg: {api_id: 2004, body: '{\"pitch\":0.0,\"yaw\":-0.3}'}}"
```

**0.3은 라디안 각도임 0.3 rad ≈ 17.2° 정도

```bash
#왼팔 올려
ros2 service call /booster_rpc_service \
booster_interface/srv/RpcService \
"{msg: {api_id: 2009, body: '{\"target_posture\":{\"position\":{\"x\":0.35,\"y\":0.25,\"z\":0.10},\"orientation\":{\"roll\":0.0,\"pitch\":0.0,\"yaw\":0.0}},\"time_millis\":2000,\"hand_index\":0,\"has_aux\":false,\"new_version\":false}'}}"
```

```bash
#오른팔 올려
ros2 service call /booster_rpc_service \
booster_interface/srv/RpcService \
"{msg: {api_id: 2009, body: '{\"target_posture\":{\"position\":{\"x\":0.35,\"y\":-0.25,\"z\":0.10},\"orientation\":{\"roll\":0.0,\"pitch\":0.0,\"yaw\":0.0}},\"time_millis\":2000,\"hand_index\":1,\"has_aux\":false,\"new_version\":false}'}}"
```

```bash
#팔 가만히 있는 명령어
ros2 service call /booster_rpc_service \
booster_interface/srv/RpcService \
"{msg: {api_id: 2023, body: ''}}"
```

![aronaddabong](images/aronaddabong.png)

---

## 📖 Notes

- 현재 예제는 부스터로보틱스에서 준 예제 + 새로 개발한 예제를 포함하고 있습니다(키보드 동작)
- 다중 제어에 관한 설명은 dds 폴더의 README를 참고해주세요 [`dds/README.md`](./dds/README.md)
- 로봇 구매 대여 관련 연락은 탑로보틱스를 통해 부탁 드립니다(053-384-3023) [링크](https://toprobotics.co.kr/)

<img src="images/toprobotics.png" width="200"> 

- 개발자 질의 연락은 박승휘(seunghwi@toprobotedu.co.kr) 입니다

- 그 외 외력 감지에 관한 내용 정리 [링크](https://app.notion.com/p/3dc651941b0b80a3a7c5ce84d3978291?source=copy_link)

- 힘들었다

![kiriko](images/kiriko.png)

