import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    pkg_config = get_package_share_directory('nav2_config')
    nav2_params = os.path.join(pkg_config, 'params', 'nav2.yaml')
    sim_launch = os.path.join(pkg_config, 'launch', 'gazebo_sim.launch.py')
    bringup_dir = get_package_share_directory('nav2_bringup')
    map_yaml = '/ros2_ws/maps/indoor.yaml'
    localization_launch = os.path.join(bringup_dir, 'launch', 'localization_launch.py')
    nav2_launch = os.path.join(bringup_dir, 'launch', 'navigation_launch.py')

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument('gui', default_value='false', description='是否启动 Gazebo GUI'),

        # 共享仿真：室内世界 + diffbot + TF
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(sim_launch),
            launch_arguments={'gui': LaunchConfiguration('gui')}.items()),

        # 定位：map_server + AMCL 加载已保存固定地图（避免导航期 slam_toolbox 实时改写地图
        # 造成 global_costmap 静态层反复 resize、坐标系抖动与 self-spin）
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(localization_launch),
            launch_arguments={
                'map': map_yaml,
                'use_sim_time': 'true',
                'autostart': 'true',
                'params_file': nav2_params,
            }.items()),

        # 官方导航栈（正确的 lifecycle 激活与命名，内部成员 costmap 自动托管）
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(nav2_launch),
            launch_arguments={
                'use_sim_time': 'true',
                'autostart': 'true',
                'params_file': nav2_params,
            }.items()),
    ])