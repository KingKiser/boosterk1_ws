from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    package_dir = get_package_share_directory('k1_simulate')
    urdf_path = os.path.join(package_dir, 'urdf', 'k1.urdf')
    rviz_path = os.path.join(package_dir, 'rviz', 'k1_twin.rviz')

    with open(urdf_path, 'r', encoding='utf-8') as urdf_file:
        robot_description = urdf_file.read()

    return LaunchDescription([
        Node(package='k1_simulate',
             executable='k1_joint_bridge',
             name='k1_joint_bridge',
             output='screen'),

        Node(package='robot_state_publisher',
             executable='robot_state_publisher',
             name='k1_robot_state_publisher',
             output='screen',
             parameters=[{'robot_description': robot_description}],
             remappings=[
                 ('/joint_states', '/k1/joint_states'),
                 ('/robot_description', '/k1/robot_description'),
                 ('/tf', '/k1/tf'),
                 ('/tf_static', '/k1/tf_static')
             ]),

        Node(package='rviz2',
             executable='rviz2',
             name='k1_rviz2',
             output='screen',
             arguments=['-d', rviz_path],
             remappings=[
                 ('/tf', '/k1/tf'),
                 ('/tf_static', '/k1/tf_static')
             ]),
    ])