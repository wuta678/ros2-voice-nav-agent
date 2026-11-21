#!/usr/bin/env bash
# T02：清理当前建图/导航栈，并带 SHM profile 重启建图（规避 /dev/shm 锁残留与 DDS 发现失败）
# 用法：bash /ros2_ws/src/nav2_config/scripts/clean_remap.sh [gui:=false]
# 说明：run_mapping.sh 已内嵌 FASTRTPS_DEFAULT_PROFILES_FILE（07-016 修复）；
#       本脚本先精确清理旧进程（规避 pkill -f 自杀），清理 fastrtps 锁，再后台启动建图。
set -eo pipefail

WS_DIR=/ros2_ws
source /opt/ros/humble/setup.bash
[ -f "$WS_DIR/install/setup.bash" ] && source "$WS_DIR/install/setup.bash"

echo "== 清理旧仿真/建图/导航进程 =="
# 进程名精确 kill，避免 'pkill -9 -f gzserver' 匹配到自身 bash -c 命令行（自杀 exit 137）
for p in gzserver sync_slam_toolbox_node nav2_lifecycle_manager nav2_bt_navigator nav2_controller nav2_planner \
         map_server amcl nav2_amcl velocity_smoother behavior_server nav2_msgs_filter; do
  pkill -9 -x "$p" 2>/dev/null || true
done

# 关闭 mapping/navigation launch 主进程（python3），严谨按 PID 排除自身
SELF_PID=$$
map_pids=$(ps -eo pid,args | grep -E 'mapping\.launch\.py|navigation\.launch\.py' | grep -v grep | grep -v "$SELF_PID" | awk '{print $1}')
if [ -n "$map_pids" ]; then kill -9 $map_pids 2>/dev/null || true; fi

ros2 daemon stop 2>/dev/null || true
sleep 3

echo "== 清理 /dev/shm/fastrtps_* 残留锁 =="
rm -f /dev/shm/fastrtps_* 2>/dev/null || true

echo "== 后台重启建图 run_mapping.sh（带 SHM profile）=="
LOG="$WS_DIR/nav_remap2.log"
: > "$LOG"
run_mapping="$WS_DIR/src/nav2_config/scripts/run_mapping.sh"
if [ $# -eq 0 ]; then ARGS="gui:=false"; else ARGS="$*"; fi
nohup bash "$run_mapping" $ARGS > "$LOG" 2>&1 &
echo "MAPPING_LAUNCHED=pid=$! log=$LOG args=$ARGS tone=$(date -u +%T)"
exit 0