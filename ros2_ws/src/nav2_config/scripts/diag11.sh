#!/usr/bin/env bash
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
OUT=/ros2_ws/nav_diag11.txt
{
echo "=== $(date -u) ==="
echo "--- /cmd_vel 全部发布者与订阅者 ---"
timeout 5 ros2 topic info /cmd_vel --verbose 2>&1 | grep -aiE 'Publisher count|Subscriber count|Node name|Node namespace|Endpoint type'
echo "--- gazebo 节点(diff_drive)订阅的 cmd_vel 话题 ---"
timeout 6 ros2 node info /gazebo 2>&1 | grep -aiE 'cmd_vel|Subscribers|Publishers' | head -30
echo "--- diff_drive 是否在节点列表 ---"
timeout 4 ros2 node list 2>&1 | grep -iE 'gazebo|diff'
echo "=== end ==="
} > "$OUT" 2>&1
echo done