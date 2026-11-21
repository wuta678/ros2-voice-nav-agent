#!/bin/bash
# 两次 3s 采样 gz 位姿 + 轮角，判断线性是否推进、轮是否转
set -uo pipefail
WS_DIR=/ros2_ws
set +u; source /opt/ros/humble/setup.bash; set -u
[ -f "$WS_DIR/install/setup.bash" ] && { set +u; source "$WS_DIR/install/setup.bash"; set -u; }
export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH"
[ -f "$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml" ] && \
  export FASTRTPS_DEFAULT_PROFILES_FILE="$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml"

for i in 1 2; do
  echo "== sample $i =="
  gz model -w indoor -m diffbot -i 2>/dev/null | grep -A6 '^pose {' | grep -E 'x:|y:|z:|w:' | head -4
  gz model -w indoor -m diffbot -i 2>/dev/null | grep -E 'name: "diffbot::(left|right)_wheel_joint"' -A2 | grep -E 'name:|angle:' | head -6
  sleep 3
done