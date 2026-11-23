#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import JointState

# Manufacturer Joint ID 1..22 -> JointState array index 0..21.
# URDF naming differs from the manufacturer's shoulder-yaw/elbow labels;
# confirm the physical axis correspondence before using this for control.
URDF_JOINTS = [
    'aahead_yaw_joint',             # 0: Head Yaw
    'aahead_pitch_joint',           # 1: Head Pitch
    'aaleft_shoulder_pitch_joint',  # 2: Left Shoulder Pitch
    'left_shoulder_roll_joint',     # 3: Left Shoulder Roll
    'left_elbow_pitch_joint',       # 4: Left Shoulder Yaw (manufacturer label)
    'left_elbow_yaw_joint',         # 5: Left Elbow (manufacturer label)
    'aaright_shoulder_pitch_joint', # 6: Right Shoulder Pitch
    'right_shoulder_roll_joint',    # 7: Right Shoulder Roll
    'right_elbow_pitch_joint',      # 8: Right Shoulder Yaw (manufacturer label)
    'right_elbow_yaw_joint',        # 9: Right Elbow (manufacturer label)
    'left_hip_pitch_joint',         # 10: Left Hip Pitch
    'left_hip_roll_joint',          # 11: Left Hip Roll
    'left_hip_yaw_joint',           # 12: Left Hip Yaw
    'left_knee_pitch_joint',        # 13: Left Knee
    'left_ankle_pitch_joint',       # 14: Left Ankle Up
    'left_ankle_roll_joint',        # 15: Left Ankle Down
    'right_hip_pitch_joint',        # 16: Right Hip Pitch
    'right_hip_roll_joint',         # 17: Right Hip Roll
    'right_hip_yaw_joint',          # 18: Right Hip Yaw
    'right_knee_pitch_joint',       # 19: Right Knee
    'right_ankle_pitch_joint',      # 20: Right Ankle Up
    'right_ankle_roll_joint',       # 21: Right Ankle Down
]


class K1JointBridge(Node):
    def __init__(self):
        super().__init__('k1_joint_bridge')
        sub_qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT)
        self.sub = self.create_subscription(
            JointState, '/joint_states', self.receive, sub_qos
        )
        self.pub = self.create_publisher(JointState, '/k1/joint_states', 10)
        self.get_logger().info('K1 JointState -> RViz bridge started (22 joints)')

    def receive(self, msg):
        count = len(URDF_JOINTS)
        if len(msg.position) < count:
            self.get_logger().warn(
                f'Position length {len(msg.position)}; expected at least {count}',
                throttle_duration_sec=5.0
            )
            return

        # Optional arrays must be empty or aligned with the entire source message.
        if msg.velocity and len(msg.velocity) != len(msg.position):
            self.get_logger().warn('Velocity array length mismatch', throttle_duration_sec=5.0)
            return
        if msg.effort and len(msg.effort) != len(msg.position):
            self.get_logger().warn('Effort array length mismatch', throttle_duration_sec=5.0)
            return

        output = JointState()
        output.header = msg.header
        output.name = list(URDF_JOINTS)
        output.position = list(msg.position[:count])
        if msg.velocity:
            output.velocity = list(msg.velocity[:count])
        if msg.effort:
            output.effort = list(msg.effort[:count])
        self.pub.publish(output)


def main(args=None):
    rclpy.init(args=args)
    node = K1JointBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()