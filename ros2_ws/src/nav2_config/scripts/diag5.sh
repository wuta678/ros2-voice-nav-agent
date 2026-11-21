#!/usr/bin/env bash
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
OUT=/ros2_ws/nav_diag5.txt
{
echo "=== $(date -u) tf 12s 完整帧对比 ==="
timeout 12 ros2 topic echo /tf 2>/dev/null | grep -aE 'frame_id:|child_frame_id:' | tr -d ' ' | sort | uniq -c
echo "=== 是否有任一父帧==map 的行 ==="
timeout 6 ros2 topic echo /tf 2>/dev/null | awk '/frame_id: map/{c++} END{print "frame_id==map 次数: " c}'
echo "=== end ==="
} > "$OUT" 2>&1
echo done