#!/bin/bash
# 发布 /initialpose 触发 AMCL 全局定位（Nav2 amcl 依赖该话题，参数 initial_pose 不总是被采纳）
set -eo pipefail
WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"
case ":$AMENT_PREFIX_PATH:" in *":$WS_DIR/install:"*) ;; *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;; esac
if [ -f "$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml" ]; then
  export FASTRTPS_DEFAULT_PROFILES_FILE="$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml"
fi

# 用法: bash exp_initpose.sh <x> <y> [yaw]  （默认 1.5 0 0，与 gazebo_sim.launch.py 新起点一致）
X="${1:-1.5}"
Y="${2:-0.0}"
YAW="${3:-0.0}"
W=$(python3 -c "import math;print(round(math.cos($YAW/2.0),6))")
Z=$(python3 -c "import math;print(round(math.sin($YAW/2.0),6))")

echo "== 发布 /initialpose ($X,$Y,yaw=$YAW) =="
for i in 1 2 3; do
  ros2 topic pub /initialpose geometry_msgs/msg/PoseWithCovarianceStamped \
    "{header: {frame_id: map}, pose: {pose: {position: {x: $X, y: $Y, z: 0.0}, orientation: {w: $W, z: $Z}}}}" --once 2>&1 | grep -iE 'publish|error' | head -2
  sleep 1.5
done

echo "== 等 AMCL 收敛并广播，采样 amcl_pose 8s =="
sleep 4
timeout 8 ros2 topic echo /amcl_pose 2>/dev/null | grep -E 'x:|y:|w:|frame_id' | head -10 || echo "no amcl_pose"

echo "== tf map->odom =="
timeout 5 ros2 run tf2_ros tf2_echo map odom 2>/dev/null | grep -E 'Translation|Rotation' | head -4 || echo "no tf"
echo "== done =="