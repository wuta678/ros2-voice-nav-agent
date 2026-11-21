#!/bin/bash
# 强制重建 nav2_config 包并确认 launch 已更新为 localization(AMCL)
set -eo pipefail
source /opt/ros/humble/setup.bash
cd /ros2_ws
echo "== colcon build nav2_config =="
colcon build --merge-install --packages-select nav2_config 2>&1 | tail -15
echo "== 校验 install launch =="
grep -n 'localization_launch\|map_yaml' install/share/nav2_config/launch/navigation.launch.py || echo "!! 仍是旧版"
echo "== build done =="