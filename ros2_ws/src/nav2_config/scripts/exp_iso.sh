#!/bin/bash
# 隔离验证 diff_drive 物理链路：临时停掉 Nav2 velocity_smoother 对 /cmd_vel 的持续输出，
# 独占发布受控速度，看车是否真正移动。
# 若 dist≈0.3*sim_time -> diff_drive/物理健康，问题在 Nav2 命令调度（self-spin）。
# 若 dist≈0            -> diff_drive 或 gazebo 物理不执行命令速度。
set -eo pipefail
WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"
case ":$AMENT_PREFIX_PATH:" in *":$WS_DIR/install:"*) ;; *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;; esac

echo "== deactivate velocity_smoother (停止其 /cmd_vel 输出) =="
ros2 lifecycle set velocity_smoother deactivate 2>&1 || echo "deactivate rc=$?"
sleep 3

echo "== 独占受控直线实验 linear.x=0.3 8s =="
timeout 25 bash "$WS_DIR/src/nav2_config/scripts/exp_cmdvel.sh" 0.3 0.0 8.0 > "$WS_DIR/nav_exp_iso.txt" 2>&1
cat "$WS_DIR/nav_exp_iso.txt"

echo "== reactivate velocity_smoother =="
ros2 lifecycle set velocity_smoother activate 2>&1 || echo "activate rc=$?"
echo "== done =="