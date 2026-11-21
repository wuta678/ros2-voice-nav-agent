#!/bin/bash
# 彻底清理残留的仿真/ROS 导航进程，确保全系统仅一套 gzserver + 一个导航栈
# （对齐 07-008 教训：多 gzserver/残留节点会造成幽灵 odom、命令不对应的脏状态）。
set -eo pipefail
echo "== 清理前 == "
ps -eo pid,etime,comm | grep -iE 'gzserver|gzclient|ros2 launch|joint_state_publish|robot_state_publish|slam|amcl|nav2|costmap|map_server|spawn|lifecycle|exp_' | grep -v grep || true

pkill -9 gzserver 2>/dev/null || true
pkill -9 gzclient 2>/dev/null || true
pkill -9 -f 'ros2 launch' 2>/dev/null || true
pkill -9 -f joint_state_publisher 2>/dev/null || true
pkill -9 -f robot_state_publisher 2>/dev/null || true
pkill -9 -f slam_toolbox 2>/dev/null || true
pkill -9 -f amcl 2>/dev/null || true
pkill -9 -f map_server 2>/dev/null || true
pkill -9 -f spawn_entity 2>/dev/null || true
pkill -9 -f lifecycle_manager 2>/dev/null || true
pkill -9 -f exp_cmdvel 2>/dev/null || true
pkill -9 -f exp_wheel 2>/dev/null || true
pkill -9 -f exp_gazwheel 2>/dev/null || true
sleep 2

source /opt/ros/humble/setup.bash
ros2 daemon stop 2>/dev/null || true
sleep 1

echo "== 清理后确认（应只剩系统进程/无 gzserver）=="
ps -eo pid,etime,comm | grep -iE 'gzserver|gzclient|ros2 launch|joint_state_publish|robot_state_publish|slam|amcl|nav2|costmap|map_server|spawn|lifecycle' | grep -v grep || echo OK_NO_ROS_SIM
echo "== clean done =="