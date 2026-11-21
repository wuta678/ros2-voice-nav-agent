#!/usr/bin/env bash
# 迭代0：构建 ROS2 功能包（T01：robot_description / robot_gazebo）
# 用法：scripts/build.sh [packages...]
set -eo pipefail

# 保证无论从哪个目录调用都能定位到 ros2_ws
cd "$(dirname "$0")/../ros2_ws"

# ROS 的 setup.bash 会引用可能未定义的环境变量（如 AMENT_TRACE_SETUP_FILES），
# 在 set -u 下 source 会报 "unbound variable"。因此 source 环境前后临时关闭 -u。
set +u
source /opt/ros/humble/setup.bash
# 已有构建产物则叠加当前工作区环境（首次构建时 install/ 可能不存在）
if [ -f install/setup.bash ]; then
  source install/setup.bash
fi
set -u

DEFAULT_PKGS=("robot_description" "robot_gazebo")
if [ "$#" -gt 0 ]; then
  ARGS=("$@")
else
  ARGS=("${DEFAULT_PKGS[@]}")
fi

echo "==> colcon build --packages-select ${ARGS[*]}"
# 注：使用普通 install（非 --symlink-install）。
# Windows 宿主挂载的共享卷无法正确落地 Linux symlink，导致 install/ 内包资源（如 ament_index）缺失。
colcon build --merge-install --packages-select "${ARGS[@]}"

# 构建后刷新当前环境（install/setup.bash 应已生成）
set +u
source install/setup.bash
set -u
echo "==> 构建通过，source 环境完成"