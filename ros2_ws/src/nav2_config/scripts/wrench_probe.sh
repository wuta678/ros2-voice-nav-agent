#!/usr/bin/env bash
# 监听 diffbot 驱动轮 wrench（施加的力/扭矩）同时发直行命令。
# 若 wrench 有力而车不动 -> 轮地无有效接触反应；若 wrench 为 0 -> diff_drive 未真正施力。
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
export FASTRTPS_DEFAULT_PROFILES_FILE=/ros2_ws/install/share/nav2_config/params/shm_fastdds.xml

( gz topic -e -t /gazebo/indoor/diffbot/left_wheel/wrench > /ros2_ws/wrench.log 2>&1 ) &
GPS=$!
# 短暂等 gz 订阅建连
sleep 2
python3 /ros2_ws/src/nav2_config/scripts/exp_cmdvel.py 0.3 0.0 3.0 > /ros2_ws/wrench_drive.log 2>&1
sleep 1
kill $GPS 2>/dev/null
echo "=== WRENCH (left_wheel) ==="
head -80 /ros2_ws/wrench.log
echo "=== DRIVE ==="
grep RESULT /ros2_ws/wrench_drive.log
exit 0