#!/bin/bash
# 隔离实验：用 /apply_body_wrench 给 base_link 施加前向 25N 2s，
# dump 前后 gz 位姿，判断车体平动自由度物理可行性。
set -eo pipefail
WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"
export FASTRTPS_DEFAULT_PROFILES_FILE="$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml"

gz model -w indoor -m diffbot -i > "$WS_DIR/wrench_before.txt" 2>&1
timeout 20 ros2 service call /apply_body_wrench gazebo_msgs/srv/ApplyBodyWrench \
  '{"body_name":"diffbot::base_link","reference_frame":"world","reference_point":{"x":0.0,"y":0.0,"z":0.0},"wrench":{"force":{"x":25.0,"y":0.0,"z":0.0},"torque":{"x":0.0,"y":0.0,"z":0.0}},"duration":{"sec":2,"nanosec":0}}' \
  > "$WS_DIR/wrench_call.txt" 2>&1 || echo "CALL_FAILED rc=$?"
sleep 4
gz model -w indoor -m diffbot -i > "$WS_DIR/wrench_after.txt" 2>&1
echo done