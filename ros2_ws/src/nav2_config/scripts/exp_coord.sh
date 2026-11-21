#!/bin/bash
# 采集坐标系快照：地图信息 / AMCL位姿(map系) / odom位姿 / map->odom tf / robot本体系
set -eo pipefail
WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"
case ":$AMENT_PREFIX_PATH:" in *":$WS_DIR/install:"*) ;; *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;; esac

echo "========== /map 元数据 =========="
timeout 6 ros2 topic echo /map --once 2>/dev/null | grep -E 'width:|height:|resolution:|origin|x:|y:|z:|w:|sec:|nanosec:|frame_id' | head -30 || echo "no /map"

echo "========== /map meta 高信息量 =========="
timeout 6 ros2 topic echo /map --once 2>/dev/null | grep -E 'width:|height:|resolution:|x:|y:' | head -12 || true

echo "========== /amcl_pose (robot in map frame) =========="
timeout 6 ros2 topic echo /amcl_pose --once 2>/dev/null | grep -E 'x:|y:|z:|w:|frame_id|sec:' | head -20 || echo "no amcl_pose"

echo "========== /odom (base_footprint in odom) =========="
timeout 6 ros2 topic echo /odom --once 2>/dev/null | grep -E 'x:|y:|z:|w:|frame_id' | head -14 || echo "no odom"

echo "========== tf map->odom 采样 =========="
for i in 1 2 3 4 5; do
  timeout 4 ros2 run tf2_ros tf2_echo map odom 2>/dev/null | grep -E 'Translation|Rotation' | head -2
  echo "--"
done
echo "== done coords =="