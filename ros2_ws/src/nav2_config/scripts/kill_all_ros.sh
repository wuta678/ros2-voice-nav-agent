#!/bin/bash
# 彻底清场 v2：杀掉所有残留 cmd_vel 发布者/Nav2/巡航/daemon，防止 /cmd_vel 被劫持与多控制器打架。
for p in "exp_cmdvel" "exp_drive" "waypoint_follower" "velocity_smoother" \
         "wrench_probe" "slam_toolbox" "lifecycle_manager" "robot_state_pub" \
         "joint_state_pub" "spawn_entity" "gzserver" "gzclient" "gzclient" \
         "ros2 launch" "ros2daemon" "ros2-daemon" "py_launch_headless" \
         "launch.launch" "controller_server" "planner_server" "bt_navigator" \
         "amcl" "map_server" "behavior_server" "nav2_recoveries"; do
  pkill -9 -f "$p" 2>/dev/null || true
done
sleep 2
echo "--- remaining (should be empty) ---"
ps aux | grep -iE 'gzserver|gzclient|slam|exp_|velocity|waypoint|nav2|launch|robot_state|joint_state|ros2' | grep -v grep || echo "clean"