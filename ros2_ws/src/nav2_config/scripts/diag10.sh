#!/usr/bin/env bash
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
OUT=/ros2_ws/nav_diag10.txt
{
echo "=== $(date -u) 两次读取 odom(yaw) 判断是否真转 ==="
for i in 1 2; do
  echo "--- read $i ---"
  timeout 3 ros2 topic echo /odom --once 2>/dev/null | grep -aE 'x:|y:|z:' | head -6
done
echo "=== end ==="
} > "$OUT" 2>&1
echo done