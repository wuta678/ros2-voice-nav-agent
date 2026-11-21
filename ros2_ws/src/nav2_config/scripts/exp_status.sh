#!/bin/bash
# 采样当前机器人状态：odom / amcl_pose / cmd_vel / tf，用于定位导航失步诊断。
set +u
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
[ -f /ros2_ws/install/share/nav2_config/params/shm_fastdds.xml ] && export FASTRTPS_DEFAULT_PROFILES_FILE=/ros2_ws/install/share/nav2_config/params/shm_fastdds.xml

echo "== odom(4s) =="
timeout 4 ros2 topic echo /odom --once 2>/dev/null | grep -E "position|x:|y:|orientation.w" | head -6
echo "== amcl_pose(4s) =="
timeout 4 ros2 topic echo /amcl_pose --once 2>/dev/null | grep -E "x:|y:|orientation.w" | head -6
echo "== cmd_vel(3s) =="
timeout 3 ros2 topic echo /cmd_vel --once 2>/dev/null | grep -E "linear.x|angular.z" | head -4
echo "== tf map->odom(3s) =="
timeout 3 ros2 run tf2_ros tf2_echo map odom 2>/dev/null | grep -E "Translation|degree" | head -4
echo "== done =="