#!/usr/bin/env bash
# 深度诊断：生命周期状态 + tf 关键变换 + cmd_vel 发布者
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
OUT=/ros2_ws/nav_diag2.txt
{
echo "=== $(date -u) ==="
echo "--- 生命周期 ---"
for n in bt_navigator controller_server planner_server smoother_server behavior_server waypoint_follower velocity_smoother map_saver; do
  s=$(ros2 lifecycle get /$n 2>/dev/null || echo NONE)
  echo "/$n => $s"
done
echo "--- slam_toolbox 生命周期 ---"
ros2 lifecycle get /slam_toolbox 2>&1 | head -3
echo "--- lifecycle/slam/map 节点 ---"
ros2 node list 2>/dev/null | grep -iE 'lifecycle|slam|map|gazebo|robot_state'
echo "--- /tf 中 map->odom 是否有(采样) ---"
timeout 6 ros2 topic echo /tf --once 2>/dev/null | grep -aE 'child_frame_id|parent_frame_id|frame_id|translation' | head -40
echo "--- /cmd_vel 发布者 ---"
timeout 4 ros2 topic info /cmd_vel --verbose 2>&1 | grep -aiE 'Publisher count|Node name|publisher' | head -20
echo "=== end ==="
} > "$OUT" 2>&1
echo "done -> $OUT"