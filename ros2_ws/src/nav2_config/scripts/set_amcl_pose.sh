#!/usr/bin/env bash
# 设置 AMCL 初始位姿（机器人 spawn 于 (1.5, 0.0)，朝向 0），然后验证 map 帧生效
set +u
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
set -u
export FASTRTPS_DEFAULT_PROFILES_FILE=/ros2_ws/install/share/nav2_config/params/shm_fastdds.xml
X="${1:-1.5}"
Y="${2:-0.0}"
YAW="${3:-0.0}"

ros2 topic pub --once /initialpose geometry_msgs/msg/PoseWithCovarianceStamped "{
header: {frame_id: 'map'},
pose: {
  pose: {
    position: {x: $X, y: $Y, z: 0.0},
    orientation: {z: $(python3 -c "import math;print(round(math.sin($YAW/2),4))"), w: $(python3 -c "import math;print(round(math.cos($YAW/2),4))")}
  },
  covariance: [0.25,0,0,0,0,0, 0,0.25,0,0,0,0, 0,0,0,0,0,0, 0,0,0,0,0,0, 0,0,0,0,0,0, 0,0,0,0,0,0.0685]
}
}" 2>/dev/null
echo "(已设置初始位姿 ($X,$Y,$YAW))"
sleep 4
timeout 5 ros2 run tf2_ros tf2_echo map odom 2>&1 | head -n 4