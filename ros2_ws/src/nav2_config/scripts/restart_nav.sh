#!/bin/bash
# 重启带 Nav2 的完整栈（先清空纯仿真），用于深挖 costmap 'out of bounds' 与 self-spin。
set -eo pipefail
WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"
case ":$AMENT_PREFIX_PATH:" in *":$WS_DIR/install:"*) ;; *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;; esac

echo "== 清理当前仿真 =="
pkill -9 gzserver 2>/dev/null || true
pkill -9 -f 'ros2 launch' 2>/dev/null || true
pkill -9 -f lifecycle_manager 2>/dev/null || true
ros2 daemon stop 2>/dev/null || true
sleep 3

echo "== 启动完整导航栈 navigation.launch.py =="
nohup bash "$WS_DIR/src/nav2_config/scripts/run_navigation.sh" gui:=false > "$WS_DIR/nav_restart2.log" 2>&1 &
echo "launched=$(date -u +%T)"