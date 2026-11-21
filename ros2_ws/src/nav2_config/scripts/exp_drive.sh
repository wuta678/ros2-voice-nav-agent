#!/bin/bash
# T02 建图自动巡航：source 环境 + 启动 exp_drive.py。用法: bash exp_drive.sh [x] [y]
set +u
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
[ -f /ros2_ws/install/share/nav2_config/params/shm_fastdds.xml ] && export FASTRTPS_DEFAULT_PROFILES_FILE=/ros2_ws/install/share/nav2_config/params/shm_fastdds.xml
python3 /ros2_ws/src/nav2_config/scripts/exp_drive.py "$@"