#!/usr/bin/env bash
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
OUT=/ros2_ws/nav_diag8.txt
{
echo "=== $(date -u) /cmd_vel 采样 8s(导航正在执行中) ==="
timeout 8 ros2 topic echo /cmd_vel 2>/dev/null | grep -aE 'linear|angular|x:|y:|z:' | head -50
echo "--- /cmd_vel_nav(controller 输出) 采样 6s ---"
timeout 6 ros2 topic echo /cmd_vel_nav 2>/dev/null | grep -aE 'linear|angular|^ *x:|^ *y:|^ *z:' | head -40
echo "=== end ==="
} > "$OUT" 2>&1
echo done