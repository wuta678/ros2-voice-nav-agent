#!/usr/bin/env bash
# 彻底清理导航/仿真进程（解决多套实例竞争）
for pat in run_navigation.sh navigation.launch.py gzserver gzclient lifecycle_manager map_saver slam_toolbox controller_server robot_state_publisher spawn_entity ros2\ launch nav2; do
  pkill -9 -f "$pat" 2>/dev/null
done
sleep 2
echo "--- remaining ---"
ps aux | grep -E 'run_navigation|navigation.launch|gzserver|lifecycle|map_saver|slam_toolbox|controller_server|spawn_entity|robot_state' | grep -v grep || echo "ALL-CLEAN"