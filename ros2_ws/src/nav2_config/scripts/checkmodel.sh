#!/bin/bash
# 核对运行中 gz 模型的几何是否匹配当前 URDF（底盘高度/轮高/关节轴）
set -eo pipefail
WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"
date -u '+now %F %T'
gz model -w indoor -m diffbot -i > "$WS_DIR/modelinfo.txt" 2>&1 || echo "gz read fail"
echo "--- base_link pos ---"
grep -A8 'name: "diffbot::base_link"' "$WS_DIR/modelinfo.txt" | grep -E 'z:|name:' | head -2
echo "--- left_wheel pos ---"
grep -A8 'name: "diffbot::left_wheel"' "$WS_DIR/modelinfo.txt" | grep -E 'z:|name:' | head -2
echo "--- left_wheel_joint ---"
grep -A8 'name: "diffbot::left_wheel_joint"' "$WS_DIR/modelinfo.txt" | grep -E 'angle:|axis1|xyz' | head -6
echo "--- right_wheel_joint ---"
grep -A8 'name: "diffbot::right_wheel_joint"' "$WS_DIR/modelinfo.txt" | grep -E 'angle:|axis1|xyz' | head -6
echo "--- model pose (footprint base) ---"
grep -A6 'pose {' "$WS_DIR/modelinfo.txt" | grep -E 'x:|y:|z:' | head -5