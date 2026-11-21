#!/usr/bin/env bash
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
OUT=/ros2_ws/nav_diag9.txt
{
echo "=== $(date -u) global plan(/plan) ==="
timeout 4 ros2 topic echo /plan --once 2>&1 | head -30
echo "--- /plan hz ---"
timeout 4 ros2 topic hz /plan 2>&1 | head -4
echo "--- 当前 odom 机器人位姿(map 系,通过 /pose) ---"
timeout 3 ros2 topic echo /pose --once 2>&1 | grep -aE 'x:|y:' | head -4
echo "=== end ==="
} > "$OUT" 2>&1
echo done