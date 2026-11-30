# rviz2 시뮬 추가  

- 워크 스페이스 경로에서 launch 실행

- 기본 시뮬레이터 실행 및 rviz2 상의 관절 조작

```bash
ros2 launch k1_simulate display.launch.py
```

- 디지털 트윈을 위한 rviz2 시뮬레이터 반드시 로봇과 같이 켜 놓을 것(로봇 관절 이동시 시뮬레이터 관절도 같이 움직임)

```bash
ros2 launch k1_simulate live.launch.py
```

