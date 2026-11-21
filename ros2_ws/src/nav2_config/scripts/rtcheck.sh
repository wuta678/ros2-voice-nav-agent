#!/bin/bash
# 采样 gz 实况位姿 + odom 报称位姿 + 轮角，判断车是否真在动。
set -uo pipefail
WS_DIR=/ros2_ws
set +u; source /opt/ros/humble/setup.bash; set -u
[ -f "$WS_DIR/install/setup.bash" ] && { set +u; source "$WS_DIR/install/setup.bash"; set -u; }
export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH"
[ -f "$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml" ] && \
  export FASTRTPS_DEFAULT_PROFILES_FILE="$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml"

echo "== gz model pose =="
gz model -w indoor -m diffbot -i 2>/dev/null | grep -A6 '^pose {' | grep -E 'x:|y:|z:' | head -3
echo "== odom (once) =="
timeout 4 ros2 topic echo /odom --once 2>/dev/null | grep -E 'x:|y:|orientation.w|orientation.z' | head -6
echo "== wheel angles (gz) =="
gz model -w indoor -m diffbot -i 2>/dev/null | grep -E 'name: "diffbot::(left|right)_wheel_joint"' -A4 | grep -E 'name:|angle:' | head -6
echo "== cmd_vel (once) =="
timeout 3 ros2 topic echo /cmd_vel --once 2>/dev/null | grep -E 'linear.x|angular.z' | head -4
echo done