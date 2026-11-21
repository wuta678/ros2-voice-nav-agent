#!/bin/bash
# 抓取 /cmd_vel 实际流量 12s，分析是否有 Nav2 节点在发非零自旋/直线命令覆盖。
set -eo pipefail
WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"
case ":$AMENT_PREFIX_PATH:" in *":$WS_DIR/install:"*) ;; *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;; esac
echo "== 抓 /cmd_vel 12s =="
timeout 12 ros2 topic echo /cmd_vel 2>&1 |
  grep -E 'x:|y:|z:' | head -60 > "$WS_DIR/nav_exp_echo.txt" 2>&1 || true
echo "== count =="
wc -l "$WS_DIR/nav_exp_echo.txt" 2>/dev/null || echo "empty"
echo "== head =="
head -40 "$WS_DIR/nav_exp_echo.txt" 2>/dev/null || true
echo "== done =="