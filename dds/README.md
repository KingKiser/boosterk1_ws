# 다중 제어 설정 가이드

> 만약에 로봇을 두 대 이상 운용할 경우 서로 DDS ip가 설정되어 같은 이더넷 망 안에서 충돌되어 빨간 불이 점등됩니다.  
> 이럴 때 젯슨 오린 나노 단에서 서로의 ip를 차단하여 충돌 이슈를 해결하면 빨간 불이 사라지고 아래의 방법을 터미널에 적용하여 PC 한 대에서 다중 제어를 할 수 있습니다

### 예시

![ddssetimage](../images/ddssetimage.png)

- robot1의 아이피(192.168.0.58) 
- robot2의 아이피(192.168.0.12) 

먼저 방화벽 규칙 설정을 저장할 수 있게 다음 패키지를 설치해주세요

```bash
sudo apt update
sudo apt install -y iptables-persistent
```

이후 각 로봇에 서로의 ip를 차단하여 저장해주세요

```bash
#robot1에 robot2의 ip 차단
sudo iptables -I INPUT -s 192.168.0.12 -j DROP
sudo iptables -I OUTPUT -d 192.168.0.12 -j DROP
sudo netfilter-persistent save
```

```bash
#robot2에 robot1의 ip 차단
sudo iptables -I INPUT -s 192.168.0.58 -j DROP
sudo iptables -I OUTPUT -d 192.168.0.58 -j DROP
sudo netfilter-persistent save
```

저장된 규칙 확인 및 기타 명령어들
```bash
#저장된 규칙 확인
sudo cat /etc/iptables/rules.v4
 
#부팅 시 자동 적용 설정
sudo systemctl enable netfilter-persistent 
```

이후 PC에서 원하는 로봇을 제어하고 싶을 경우 첨부된 dds 관련 xml에 로봇의 ip를 넣어 적용하여 제어하면 됩니다(해당 부분은 xml에 주석으로 표시해두었습니다)

```bash
export FASTRTPS_DEFAULT_PROFILES_FILE=~/boosterk1_ws/dds/robot1.xml
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
unset ROS_LOCALHOST_ONLY

ros2 daemon stop
pkill -f _ros2_daemon
```

참고로 이 역시 공식에선 안내해주지 않는다  
~공식 주제 뭘 알아?~

<img src="../images/aris.jpeg" width="250">  

<img src="../images/molu.png" width="250">