#!/bin/bash
# 物理层取证：发 /cmd_vel 0.3 直线期间抓左轮 wrench，判断 diff_drive 是否在物理上施力。
# - wrench 非零持续 -> 命令已到物理，但车不前进 => 接触/打滑/摩擦问题
# - wrench 为零     -> diff_drive 未向物理施力 => 插件未执行命令
set -eo pipefail
WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"
case ":$AMENT_PREFIX_PATH:" in *":$WS_DIR/install:"*) ;; *) export AMENT_PREFIX_PATH="$WS_DIR/install:$AMENT_PREFIX_PATH" ;; esac

ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.3}}' >/dev/null 2>&1 &
PUB_PID=$!
sleep 1
echo "== 抓 left_wheel wrench 7s (同时发 linear.x=0.3) =="
timeout 7 gz topic -e /gazebo/indoor/diffbot/left_wheel/wrench 2>&1 | sed -n '1,200p' > "$WS_DIR/nav_exp_wrench.txt" 2>&1 || true
kill $PUB_PID 2>/dev/null || true
echo "== wrench 采样数 =="
wc -l "$WS_DIR/nav_exp_wrench.txt" || echo empty
echo "== 含非零力的样例（force/torque） =="
grep -E 'force|torque|x:|y:|z:' "$WS_DIR/nav_exp_wrench.txt" | head -30 || echo "nothing"
echo "== done =="