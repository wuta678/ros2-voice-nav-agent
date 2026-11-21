#!/usr/bin/env bash
# T02：一键启动导航（室内世界 + diffbot + slam_toolbox 定位 + Nav2 导航栈）
# 容器每次全新（docker compose run --rm），~/.bashrc 不持久，故用本脚本封装环境+启动。
# 用法：/ros2_ws/src/nav2_config/scripts/run_navigation.sh [gui:=false]
set -eo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WS_DIR="$(cd "$SCRIPT_DIR/../../.." && pwd)"   # /ros2_ws
cd "$WS_DIR"

echo "==> 工作区: $WS_DIR"
set +u
source /opt/ros/humble/setup.bash
set -u

if [ ! -f "$WS_DIR/install/share/ament_index/resource_index/packages/nav2_config" ]; then
  echo "==> 未检测到 nav2_config 构建产物，先执行构建"
  colcon build --merge-install --packages-select nav2_config
  set +u
  source "$WS_DIR/install/setup.bash"
  set -u
fi

if [ -f "$WS_DIR/install/setup.bash" ]; then
  set +u
  source "$WS_DIR/install/setup.bash"
  set -u
else
  echo "!! 未找到 install/setup.bash，请先构建" >&2
  exit 1
fi

case ":$AMENT_PREFIX_PATH:" in
  *":$WS_DIR/install:"*) ;;
  *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;;
esac
case ":$COLCON_PREFIX_PATH:" in
  *":$WS_DIR/install:"*) ;;
  *) export COLCON_PREFIX_PATH="$WS_DIR/install:$COLCON_PREFIX_PATH" ;;
esac

echo "==> AMENT_PREFIX_PATH=$AMENT_PREFIX_PATH"

# 禁用 FastDDS 共享内存(SHM)传输，改用 UDPv4，规避容器 /dev/shm 受限导致的
# 即时服务/心跳跨进程发现失败（对应 07_问题与解决记录 016）。
SHM_PROFILE="$WS_DIR/install/share/nav2_config/params/shm_fastdds.xml"
if [ -f "$SHM_PROFILE" ]; then
  export FASTRTPS_DEFAULT_PROFILES_FILE="$SHM_PROFILE"
  echo "==> FASTRTPS_DEFAULT_PROFILES_FILE=$FASTRTPS_DEFAULT_PROFILES_FILE"
else
  echo "!! 未找到 shm_fastdds.xml，继续默认传输" >&2
fi

echo "==> 启动 navigation.launch.py（Gazebo + diffbot + slam_toolbox + Nav2）"
ros2 launch nav2_config navigation.launch.py "$@"