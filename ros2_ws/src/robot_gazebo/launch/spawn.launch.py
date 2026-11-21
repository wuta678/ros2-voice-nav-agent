import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    # 真实路径（parse 期解析，确保 gzserver 拿到有效 world 文件）
    pkg_gazebo = get_package_share_directory('robot_gazebo')
    pkg_desc = get_package_share_directory('robot_description')
    world_file = os.path.join(pkg_gazebo, 'worlds', 'empty.world')
    xacro_file = os.path.join(pkg_desc, 'urdf', 'diffbot.urdf.xacro')

    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    gui = LaunchConfiguration('gui', default='true')
    headless = LaunchConfiguration('headless', default='false')
    x = LaunchConfiguration('x', default='0.0')
    y = LaunchConfiguration('y', default='0.0')
    z = LaunchConfiguration('z', default='0.05')

    # 将 xacro 输出显式声明为字符串，避免 launch 把 robot_description 当 YAML 解析失败
    robot_description = ParameterValue(
        Command(['xacro ', xacro_file]),
        value_type=str)

    # headless 与 gui 均为 true 时才启动 gzclient（WSLg 无 GPU 时易崩溃，可跳过）
    gui_condition = IfCondition(gui)

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('headless', default_value='false'),
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('z', default_value='0.05'),

        # 1. Gazebo 服务端（必须先启动，使用真实 world 路径）
        ExecuteProcess(cmd=['gzserver', '-s', 'libgazebo_ros_init.so',
                            '-s', 'libgazebo_ros_factory.so', '--verbose', world_file],
                       output='screen'),

        # 2. Gazebo 客户端（仅 gui=true 时启动）
        ExecuteProcess(cmd=['gzclient'], output='screen', condition=gui_condition),

        # 3. 加载 URDF 并发布 TF
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'use_sim_time': use_sim_time,
                          'robot_description': robot_description}], output='screen'),
        Node(package='joint_state_publisher', executable='joint_state_publisher',
             parameters=[{'use_sim_time': use_sim_time}], output='screen'),

        # 4. 把机器人实体生成到仿真中
        Node(package='gazebo_ros', executable='spawn_entity.py',
             arguments=['-entity', 'diffbot', '-topic', 'robot_description',
                        '-x', x, '-y', y, '-z', z], output='screen'),
    ])