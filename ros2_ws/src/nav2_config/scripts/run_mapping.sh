#!/usr/bin/env bash
# T02：一键启动 SLAM 建图（室内世界 + diffbot + slam_toolbox）
# 解决：容器为 docker compose run --rm 每次全新，~/.bashrc 不持久、ROS 环境不注入。
# 本脚本随 nav2_config 源码（/ros2_ws/src/nav2_config/scripts）持久保留，任何新容器内直接运行即可。
# 用法：/ros2_ws/src/nav2_config/scripts/run_mapping.sh [gui:=false]
set -eo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WS_DIR="$(cd "$SCRIPT_DIR/../../.." && pwd)"   # /ros2_ws
cd "$WS_DIR"

echo "==> 工作区: $WS_DIR"
set +u
source /opt/ros/humble/setup.bash
set -u

# 若未构建，先构建 nav2_config（merge-install 布局）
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

# 共享卷前缀链可能失效，显式 prepend 工作区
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

echo "==> 启动 mapping.launch.py（Gazebo 室内世界 + diffbot + slam_toolbox）"
ros2 launch nav2_config mapping.launch.py "$@"