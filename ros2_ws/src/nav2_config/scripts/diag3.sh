#!/usr/bin/env bash
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
OUT=/ros2_ws/nav_diag3.txt
{
echo "=== $(date -u) ==="
echo "--- slam_toolbox node info ---"
timeout 5 ros2 node info /slam_toolbox 2>&1 | head -30
echo "--- /tf 采样 8 秒看 map->odom / odom->base ---"
timeout 8 ros2 topic echo /tf 2>/dev/null | grep -aE 'child_frame_id|parent_frame_id' | head -40
echo "--- is map->odom in tf ? ---"
timeout 3 ros2 run tf2_ros tf2_echo map odom 2>&1 | head -8
echo "=== end ==="
} > "$OUT" 2>&1
echo done