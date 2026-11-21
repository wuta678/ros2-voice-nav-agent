#!/usr/bin/env bash
# 迭代1 完整闭环启动：source 环境 + FastDDS UDP + bringup.launch.py
set -eo pipefail
cd /ros2_ws
set +u
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
set -u
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
export COLCON_PREFIX_PATH="/ros2_ws/install:$COLCON_PREFIX_PATH"
export FASTRTPS_DEFAULT_PROFILES_FILE=/ros2_ws/install/share/nav2_config/params/shm_fastdds.xml
echo "== 启动 bringup =="
ros2 launch bringup bringup.launch.py gui:=false