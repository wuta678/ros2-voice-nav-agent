#!/bin/bash
# 查看 /cmd_vel /odom 的发布者与订阅者 QoS，判断调度链是否匹配。
set -eo pipefail
WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"
case ":$AMENT_PREFIX_PATH:" in *":$WS_DIR/install:"*) ;; *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;; esac
for t in /cmd_vel; do
  echo "========== $t =========="
  ros2 topic info "$t" --verbose 2>&1 | awk '/Subscription count/{p=1} p'
done