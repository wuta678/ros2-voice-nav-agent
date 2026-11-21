#!/usr/bin/env bash
# T02：把 slam_toolbox 在线建图的结果保存为地图文件
# 用法：scripts/save_map.sh [输出目录]
#   - 默认输出到 工作区/maps/indoor.{yaml,pgm}（容器挂载 /ros2_ws，持久化到宿主 ros2_ws/maps/）
#   - slam_toolbox 建图运行中调用；随后把 maps 同步到 sim/maps/ 作为交付物。
set -eo pipefail

# 本脚本位于 /ros2_ws/src/nav2_config/scripts/save_map.sh → 工作区为 ../../..
WS_DIR="$(cd "$(dirname "$0")/../../.." && pwd)"
NAME="${NAME:-indoor}"
OUT_DIR="${1:-$WS_DIR/maps}"

mkdir -p "$OUT_DIR"

echo "==> 调用 /slam_toolbox/save_map 保存地图到 $OUT_DIR/$NAME"
ros2 service call /slam_toolbox/save_map slam_toolbox/srv/SaveMap \
  "{name: {data: '$OUT_DIR/$NAME'}}"

echo "==> 完成：$OUT_DIR/$NAME.{yaml,pgm}"
echo "==> 如需作为交付物，请同步到 sim/maps/（宿主侧）："
echo "    cp $OUT_DIR/$NAME.yaml $OUT_DIR/$NAME.pgm <项目根>/sim/maps/"