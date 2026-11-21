#!/usr/bin/env bash
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
OUT=/ros2_ws/nav_diag7.txt
{
echo "=== $(date -u) 机器人当前位置(odom->base_footprint) ==="
timeout 4 ros2 run tf2_ros tf2_echo odom base_footprint 2>&1 | grep -a 'Translation' | head -3
echo "--- /odom 原始 ---"
timeout 3 ros2 topic echo /odom --once 2>&1 | grep -aE 'x:|y:|z:' | head -6
echo "--- 是否有正在导航(bt 状态/最近 /goal_pose) ---"
timeout 3 ros2 topic echo /goal_pose --once 2>&1 | head -10
echo "=== end ==="
} > "$OUT" 2>&1
echo done