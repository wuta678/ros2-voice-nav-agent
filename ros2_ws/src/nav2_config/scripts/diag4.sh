#!/usr/bin/env bash
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
OUT=/ros2_ws/nav_diag4.txt
{
echo "=== $(date -u) ==="
echo "--- slam_toolbox /pose (是否有输出=扫描匹配正常) ---"
timeout 4 ros2 topic echo /pose --once 2>&1 | head -15
echo "--- /map 是否有数据(info) ---"
timeout 4 ros2 topic info /map --verbose 2>&1 | grep -aiE 'publication rate|Message type|publisher count' | head -10
echo "---/map hz---"
timeout 4 ros2 topic hz /map 2>&1 | head -4
echo "---/clock hz (sim 时钟是否前行)---"
timeout 4 ros2 topic hz /clock 2>&1 | head -4
echo "=== end ==="
} > "$OUT" 2>&1
echo done