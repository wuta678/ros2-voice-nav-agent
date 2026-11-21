#!/bin/bash
# 轻量启动：仅 Gazebo 室内世界 + diffbot（无 slam，用于车体物理验证）。
set -eo pipefail
WS_DIR=/ros2_ws
set +u; source /opt/ros/humble/setup.bash; set -u
[ -f "$WS_DIR/install/setup.bash" ] && { set +u; source "$WS_DIR/install/setup.bash"; set -u; }
case ":$AMENT_PREFIX_PATH:" in *":$WS_DIR/install:"*) ;; *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;; esac
SHM="$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml"
[ -f "$SHM" ] && export FASTRTPS_DEFAULT_PROFILES_FILE="$SHM"
echo "== 启动 gazebo_sim.launch.py (headless) =="
exec ros2 launch nav2_config gazebo_sim.launch.py gui:=false x:=1.5 y:=0.0 z:=0.05