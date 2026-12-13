"""Tum gorevi tek komutla baslatir:
Gazebo + gemi, hilal_node, yildiz_node, iz_node ve RViz2.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    paket = get_package_share_directory('ay_yildiz_gemi')

    # Daha once yazdigimiz launch dosyasini aynen kullan (Gazebo + gemi)
    gemi = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(paket, 'launch', 'gemi.launch.py')))

    hilal = Node(package='ay_yildiz_gemi', executable='hilal_node', output='screen')
    yildiz = Node(package='ay_yildiz_gemi', executable='yildiz_node', output='screen')
    iz = Node(package='ay_yildiz_gemi', executable='iz_node', output='screen')
    rviz = Node(
        package='rviz2', executable='rviz2',
        arguments=['-d', os.path.join(paket, 'rviz', 'ay_yildiz.rviz')],
    )

    return LaunchDescription([gemi, hilal, yildiz, iz, rviz])