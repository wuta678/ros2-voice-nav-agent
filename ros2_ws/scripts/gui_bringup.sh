#!/usr/bin/env bash
# 临时脚本：以 GUI 模式 + 宿主 X 转发(DISPLAY) 拉起完整 bringup
set +u
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
set -u
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
export COLCON_PREFIX_PATH="/ros2_ws/install:$COLCON_PREFIX_PATH"
export FASTRTPS_DEFAULT_PROFILES_FILE=/ros2_ws/install/share/nav2_config/params/shm_fastdds.xml
export DISPLAY=192.168.65.254:0.0
# 容器无 GPU：强制 llvmpipe 软件渲染（禁 indirect，间接 GL 会让 modern OGRE 崩溃）
export LIBGL_ALWAYS_SOFTWARE=1
export GALLIUM_DRIVER=llvmpipe
export LIBGL_ALWAYS_INDIRECT=0
exec ros2 launch bringup bringup.launch.py gui:=true > /tmp/bringup_gui.log 2>&1