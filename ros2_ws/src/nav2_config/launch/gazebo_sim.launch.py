import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    # 共享仿真启动：室内世界(gzserver) + diffbot + TF
    # 供 mapping.launch.py / navigation.launch.py include 复用。
    pkg_config = get_package_share_directory('nav2_config')
    pkg_desc = get_package_share_directory('robot_description')
    world_file = os.path.join(pkg_config, 'worlds', 'indoor.world')
    xacro_file = os.path.join(pkg_desc, 'urdf', 'diffbot.urdf.xacro')

    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    gui = LaunchConfiguration('gui', default='false')  # 无 GPU 环境默认不启动 gzclient
    # 起点必须落在已建 indoor 地图覆盖范围内(地图 x∈[0.269,4.82], y∈[-8.88,3.77], 仅右半边)。
    # 旧起点 (0.05,-1.4) 在地图左界 x=0.269 之外 → AMCL 起点无匹配扫描、定位漂移。
    # 改到右半部 (1.5,0)：避开立柱 pillar_a(1.0,-1.0)/pillar_c(1.5,1.5)，无内墙遮挡。
    x = LaunchConfiguration('x', default='1.5')
    y = LaunchConfiguration('y', default='0.0')
    z = LaunchConfiguration('z', default='0.05')

    # xacro 输出显式声明为字符串，避免 launch 按 YAML 解析 robot_description 失败
    robot_description = ParameterValue(
        Command(['xacro ', xacro_file]), value_type=str)

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument('gui', default_value='false'),
        DeclareLaunchArgument('x', default_value='1.5'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('z', default_value='0.05'),

        # 1. Gazebo 服务端（室内世界，真实绝对路径）
        ExecuteProcess(cmd=['gzserver', '-s', 'libgazebo_ros_init.so',
                            '-s', 'libgazebo_ros_factory.so', '--verbose', world_file],
                       output='screen'),

        # 2. Gazebo 客户端（仅 gui=true，WSLg 无 GPU 易崩）
        ExecuteProcess(cmd=['gzclient'], output='screen',
                       condition=IfCondition(gui)),

        # 3. 加载 URDF 并发布 TF
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'use_sim_time': use_sim_time,
                          'robot_description': robot_description}], output='screen'),
        Node(package='joint_state_publisher', executable='joint_state_publisher',
             parameters=[{'use_sim_time': use_sim_time}], output='screen'),

        # 4. 生成小车
        Node(package='gazebo_ros', executable='spawn_entity.py',
             arguments=['-entity', 'diffbot', '-topic', 'robot_description',
                        '-x', x, '-y', y, '-z', z], output='screen'),
    ])