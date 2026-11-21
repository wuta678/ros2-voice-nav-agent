#!/usr/bin/env bash
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
OUT=/ros2_ws/nav_diag6.txt
{
echo "=== $(date -u) ==="
echo "--- tf2_echo map odom 5s ---"
timeout 5 ros2 run tf2_ros tf2_echo map odom 2>&1 | head -14
echo "--- tf2_echo odom base_footprint 3s ---"
timeout 3 ros2 run tf2_ros tf2_echo odom base_footprint 2>&1 | head -8
echo "=== end ==="
} > "$OUT" 2>&1
echo done