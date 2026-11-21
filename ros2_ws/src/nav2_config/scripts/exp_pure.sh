#!/bin/bash
# 决定性验证：完全停掉 Nav2，只跑纯仿真(gzserver+diffbot+diff_drive)，独占 /cmd_vel 测物理响应。
# - dist≈0.3*sim_time -> diff_drive+物理健康，问题 100% 在 Nav2 层(local path/controller)。
# - dist≈0            -> diff_drive 或 gazebo 物理确实不执行命令速度。
set -eo pipefail
WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"
case ":$AMENT_PREFIX_PATH:" in *":$WS_DIR/install:"*) ;; *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;; esac

echo "== 停掉全部 Nav2/仿真，准备纯仿真 =="
pkill -9 -f 'ros2 launch' 2>/dev/null || true
pkill -9 -f lifecycle_manager 2>/dev/null || true
pkill -9 -f slam_toolbox 2>/dev/null || true
pkill -9 -f amcl 2>/dev/null || true
pkill -9 -f controller_server 2>/dev/null || true
pkill -9 -f velocity_smoother 2>/dev/null || true
pkill -9 gzserver 2>/dev/null || true
pkill -9 -f joint_state_publisher 2>/dev/null || true
pkill -9 -f robot_state_publisher 2>/dev/null || true
ros2 daemon stop 2>/dev/null || true
sleep 3

echo "== 启动纯仿真 gazebo_sim.launch.py (无 Nav2) =="
nohup ros2 launch nav2_config gazebo_sim.launch.py gui:=false > "$WS_DIR/nav_pure_sim.log" 2>&1 &
LAUNCH_PID=$!

# 等 odom 就绪
odb=false
for i in $(seq 1 45); do
  if ros2 topic list 2>/dev/null | grep -qx '/odom'; then odb=true; break; fi
  sleep 1
done
if [ "$odb" != "true" ]; then
  echo "== odom 未就绪，纯仿真启动日志 =="
  tail -30 "$WS_DIR/nav_pure_sim.log" || true
  echo "RESULT: NO_ODOM"; kill $LAUNCH_PID 2>/dev/null; exit 1
fi
echo "== odom 就绪，独占 /cmd_vel 直线实验 =="
timeout 25 bash "$WS_DIR/src/nav2_config/scripts/exp_cmdvel.sh" 0.3 0.0 8.0 > "$WS_DIR/nav_exp_pure.txt" 2>&1
cat "$WS_DIR/nav_exp_pure.txt"
echo "== done (pure sim) =="