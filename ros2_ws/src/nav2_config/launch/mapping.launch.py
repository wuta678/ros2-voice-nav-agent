import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg_config = get_package_share_directory('nav2_config')
    slam_params = os.path.join(pkg_config, 'params', 'slam_toolbox.yaml')
    sim_launch = os.path.join(pkg_config, 'launch', 'gazebo_sim.launch.py')

    gui = LaunchConfiguration('gui', default='true')  # 观察时 GUI 默认开启；可 gui:=false 转无头

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument('gui', default_value='true'),

        # 共享仿真：室内世界 + diffbot + TF（gui 由命令行透传）
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(sim_launch),
            launch_arguments={'gui': gui}.items()),

        # slam_toolbox 在线建图，发布 /map（显式再设一次 use_sim_time，双重保险）
        Node(package='slam_toolbox', executable='sync_slam_toolbox_node',
             name='slam_toolbox', output='screen',
             parameters=[{'use_sim_time': True}, slam_params]),

        # 把 slam_toolbox 拉起为 active（autostart）
        Node(package='nav2_lifecycle_manager', executable='lifecycle_manager',
             name='lifecycle_manager_slam', output='screen',
             parameters=[{'use_sim_time': True,
                          'autostart': True,
                          'node_names': ['slam_toolbox']}]),
    ])