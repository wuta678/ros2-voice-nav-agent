#!/bin/bash
# mapdrive 包装：source 环境 + SHM，运行 gz-feedback waypoint 建图驱动
set -eo pipefail
WS_DIR=/ros2_ws
set +u; source /opt/ros/humble/setup.bash; set -u
[ -f "$WS_DIR/install/setup.bash" ] && { set +u; source "$WS_DIR/install/setup.bash"; set -u; }
case ":$AMENT_PREFIX_PATH:" in *":$WS_DIR/install:"*) ;; *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;; esac
[ -f "$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml" ] && \
  export FASTRTPS_DEFAULT_PROFILES_FILE="$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml"
python3 "$WS_DIR/src/nav2_config/scripts/mapdrive.py"