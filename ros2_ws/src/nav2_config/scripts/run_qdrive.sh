#!/bin/bash
# 直行物理验证：source 环境后跑 qdrive.py（发 0.3m/s 5s，量化轮转 vs 车身位移）
set -eo pipefail
WS_DIR=/ros2_ws
set +u; source /opt/ros/humble/setup.bash; set -u
[ -f "$WS_DIR/install/setup.bash" ] && { set +u; source "$WS_DIR/install/setup.bash"; set -u; }
case ":$AMENT_PREFIX_PATH:" in *":$WS_DIR/install:"*) ;; *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;; esac
[ -f "$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml" ] && \
  export FASTRTPS_DEFAULT_PROFILES_FILE="$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml"
python3 "$WS_DIR/src/nav2_config/scripts/qdrive.py"