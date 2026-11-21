#!/bin/bash
# 受控速度实验包装：source ROS 环境后跑 exp_cmdvel.py（见该文件判定逻辑）。
set -eo pipefail
WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"
case ":$AMENT_PREFIX_PATH:" in
  *":$WS_DIR/install:"*) ;;
  *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;;
esac
echo "=== $(date -u) 受控速度实验: linear.x=$1 angular.z=$2 duration=$3 ==="
python3 "$WS_DIR/src/nav2_config/scripts/exp_cmdvel.py" "$@"