"""迭代1 总启动：Gazebo + AMCL + Nav2（复用 navigation.launch.py）+ rag_node + llm_agent + nav_bridge。

用法：ros2 launch bringup bringup.launch.py   （或包一层 run 脚本带 FASTRTPS UDP profile）
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg_bringup = get_package_share_directory('bringup')
    pkg_config = get_package_share_directory('nav2_config')
    nav_launch = os.path.join(pkg_config, 'launch', 'navigation.launch.py')

    # 容器 /dev/shm 受限：统一 FastDDS UDPv4，确保 AI 节点与 Nav2 服务/action 跨进程可发现（见 016）
    shm_profile = os.path.join(pkg_config, 'params', 'shm_fastdds.xml')

    gui_arg = LaunchConfiguration('gui')

    return LaunchDescription([
        SetEnvironmentVariable('FASTRTPS_DEFAULT_PROFILES_FILE', shm_profile),

        DeclareLaunchArgument('gui', default_value='false', description='是否启动 Gazebo GUI'),

        # 共享仿真 + AMCL 定位 + Nav2 导航（自带 map /ros2_ws/maps/indoor.yaml）
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(nav_launch),
            launch_arguments={'gui': gui_arg}.items()),

        # RAG 服务节点（启动即幂等构建索引），/rag_query
        Node(package='rag_kb', executable='rag_node', name='rag_node', output='screen'),

        # 意图判定 + Function Calling，/voice_text → /llm_response / /navigate_to
        Node(package='llm_agent', executable='agent', name='llm_agent', output='screen'),

        # 地点解析 → NavigateToPose，/navigate_to → Nav2
        Node(package='nav_bridge', executable='nav_bridge', name='nav_bridge', output='screen'),

        # 迭代2 语音闭环：宿主 ASR 桥接文本 → /voice_text；/llm_response → Edge-TTS 语音
        Node(package='voice_input', executable='voice_input_node', name='voice_input_node', output='screen'),
        Node(package='tts_node', executable='tts_node', name='tts_node', output='screen'),
    ])