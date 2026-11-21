#!/usr/bin/env bash
# 受控旋转测试：直接向 /cmd_vel 发 angular.z=0.5，读 odom yaw 变化量
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
OUT=/ros2_ws/nav_diag12.txt
yaw() { timeout 3 ros2 topic echo /odom --once 2>/dev/null | awk '/orientation:/{getline;split($0,a," ");gsub(",","",a[2]); print a[2]}'; }
{
echo "=== $(date -u) 受控旋转测试: cmd_vel angular.z=0.5 持续3s ==="
# 后台发布 3 秒
( timeout 3 ros2 topic pub -r 20 /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.0}, angular: {z: 0.5}}' >/dev/null 2>&1 ) &
PUB=$!
Y1=$(yaw); echo "yaw_start=$Y1"
wait $PUB
Y2=$(yaw); echo "yaw_end=$Y2"
echo "=== end ==="
} > "$OUT" 2>&1
echo done