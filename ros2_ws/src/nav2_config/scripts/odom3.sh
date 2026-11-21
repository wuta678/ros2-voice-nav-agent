#!/bin/bash
set -uo pipefail
WS_DIR=/ros2_ws
set +u; source /opt/ros/humble/setup.bash; set -u
[ -f "$WS_DIR/install/setup.bash" ] && { set +u; source "$WS_DIR/install/setup.bash"; set -u; }
export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH"
[ -f "$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml" ] && \
  export FASTRTPS_DEFAULT_PROFILES_FILE="$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml"

for i in 1 2; do
  echo "== s$i pos.z-yaw =="
  timeout 3 ros2 topic echo /odom --once --field pose.pose.orientation.z 2>/dev/null | head -1
  timeout 3 ros2 topic echo /odom --once --field pose.pose.position.x 2>/dev/null | head -1
  sleep 3
done