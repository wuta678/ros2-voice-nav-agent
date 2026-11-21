#!/usr/bin/env bash
# 迭代0：启动 Gazebo 仿真并生成差速小车（T01 验收）
# 用法：scripts/run_sim.sh
set -eo pipefail

# 根据本脚本位置，解析出 ros2_ws 的绝对路径，避免受当前目录影响
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WS_DIR="$(cd "$SCRIPT_DIR/../ros2_ws" && pwd)"
cd "$WS_DIR"

echo "==> 工作区: $WS_DIR"

set +u
source /opt/ros/humble/setup.bash
set -u

# 若目标包尚未构建（merge-install 布局下包索引在 install/share/ament_index/ 下），先执行构建
if [ ! -f "$WS_DIR/install/share/ament_index/resource_index/packages/robot_gazebo" ]; then
  echo "==> 未检测到 robot_gazebo 构建产物，先执行构建"
  "$SCRIPT_DIR/build.sh"
fi

# (1) 显式叠加工作区环境
if [ -f "$WS_DIR/install/setup.bash" ]; then
  set +u
  source "$WS_DIR/install/setup.bash"
  set -u
else
  echo "!! 未找到 $WS_DIR/install/setup.bash，请先运行 scripts/build.sh" >&2
  exit 1
fi

# (2) 共享卷上 colcon 前缀链可能未正确注入工作区前缀，这里显式 prepend，
#     确保 ros2 能发现 /ros2_ws/install 中的包。
case ":$AMENT_PREFIX_PATH:" in
  *":$WS_DIR/install:"*) ;;
  *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;;
esac
case ":$COLCON_PREFIX_PATH:" in
  *":$WS_DIR/install:"*) ;;
  *) export COLCON_PREFIX_PATH="$WS_DIR/install:$COLCON_PREFIX_PATH" ;;
esac

# 诊断：确认工作区已加入 ament 前缀路径
echo "==> AMENT_PREFIX_PATH=$AMENT_PREFIX_PATH"

echo "==> 启动 spawn.launch.py（Gazebo + robot_state_publisher + spawn）"
ros2 launch robot_gazebo spawn.launch.py "$@"