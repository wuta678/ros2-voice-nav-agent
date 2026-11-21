#!/usr/bin/env bash
# 切到导航栈：清理全部建图/旧进程，干净启动 navigation.launch.py，供二分定位车体驱动。
WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"

for p in gzserver sync_slam_toolbox_node nav2_lifecycle_manager nav2_bt_navigator nav2_controller \
         nav2_planner map_server amcl nav2_amcl velocity_smoother behavior_server controller_server \
         smoother_server bt_navigator waypoint_follower planner_server joint_state_publisher robot_state_publisher; do
  pkill -9 -x "$p" 2>/dev/null || true
done
SELF=$$
for pid in $(ps -eo pid,args | grep -E 'mapping|navigation|gz_sim|run_mapping|run_navigation' | grep -v grep | grep -v "$SELF" | awk '{print $1}'); do
  [ -n "$pid" ] && kill -9 "$pid" 2>/dev/null
done
ros2 daemon stop 2>/dev/null || true
sleep 3
rm -f /dev/shm/fastrtps_* 2>/dev/null

LOG="$WS_DIR/nav_test_stack.log"
: > "$LOG"
nohup bash "$WS_DIR/src/nav2_config/scripts/run_navigation.sh" gui:=false > "$LOG" 2>&1 &
echo "NAV_STACK_STARTED pid=$! log=$LOG tone=$(date -u +%T)"
exit 0