#!/bin/bash
# 带 SHM profile 采集 AMCL 位姿与 out-of-bounds 状态
set -eo pipefail
WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"
case ":$AMENT_PREFIX_PATH:" in *":$WS_DIR/install:"*) ;; *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;; esac
if [ -f "$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml" ]; then
  export FASTRTPS_DEFAULT_PROFILES_FILE="$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml"
fi

echo "== amcl_pose 持续 8s =="
timeout 8 ros2 topic echo /amcl_pose 2>/dev/null | grep -E 'x:|y:|w:|frame_id' | head -12 || echo "no amcl_pose"

echo "== tf map->odom =="
timeout 5 ros2 run tf2_ros tf2_echo map odom 2>/dev/null | grep -E 'Translation|Rotation' | head -4 || true

echo "== log out-of-bounds 计数 =="
grep -c 'out of bounds' "$WS_DIR/nav_restart2.log" 2>/dev/null || echo 0
echo "== done =="