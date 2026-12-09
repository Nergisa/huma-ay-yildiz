"""Gazebo'yu deniz dunyasiyla acar ve gemiyi ekler."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    # 1) Paketimizin kurulu oldugu klasoru bul (install/ay_yildiz_gemi/share/...)
    paket = get_package_share_directory('ay_yildiz_gemi')
    dunya = os.path.join(paket, 'worlds', 'deniz.world')
    with open(os.path.join(paket, 'urdf', 'gemi.urdf')) as f:
        gemi_urdf = f.read()

    # 2) Terminal 1'de elle yaptigin: ros2 launch gazebo_ros gazebo.launch.py
    #    Fark: artik kendi dunyamizi veriyoruz.
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')),
        launch_arguments={'world': dunya}.items(),
    )

    # 3) Geminin tarifini /robot_description topic'ine yayinlar.
    #    Gemiyi eklemek ve ileride RViz'de gostermek icin kullanacagiz.
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': gemi_urdf}],
        output='screen',
    )

    # 4) Terminal 2'de elle yaptigin: ros2 run gazebo_ros spawn_entity.py ...
    gemi_ekle = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-entity', 'gemi', '-topic', 'robot_description', '-z', '0.05'],
        output='screen',
    )

    # 5) Hepsini birlikte baslat
    return LaunchDescription([gazebo, robot_state_publisher, gemi_ekle])