#!/usr/bin/env bash
# T02 导航验收：发送导航目标。用法: bash run_goal.sh <x> <y> [yaw]
set +u
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
export FASTRTPS_DEFAULT_PROFILES_FILE=/ros2_ws/install/share/nav2_config/params/shm_fastdds.xml
set -u
python3 /ros2_ws/src/nav2_config/scripts/send_goal.py "$@"