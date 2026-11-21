#!/usr/bin/env bash
# 诊断 Nav2 / slam 运行状态，结果写到共享卷 /ros2_ws/nav_diag.txt（宿主机可见，我可直接读取）
# 用法：bash /ros2_ws/src/nav2_config/scripts/diag_nav.sh
set +u
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
set -u
case ":$AMENT_PREFIX_PATH:" in *":/ros2_ws/install:"*) ;; *) export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH" ;; esac
case ":$COLCON_PREFIX_PATH:" in *":/ros2_ws/install:"*) ;; *) export COLCON_PREFIX_PATH="/ros2_ws/install:$COLCON_PREFIX_PATH" ;; esac

OUT=/ros2_ws/nav_diag.txt
{
  echo "=== $(date) ==="
  echo "== gzserver 进程 =="
  ps -ef | grep -i gzserver | grep -v grep
  echo
  echo "== 生命周期状态 =="
  for n in /bt_navigator /controller_server /planner_server /slam_toolbox /lifecycle_manager /lifecycle_manager_slam; do
    echo "-- $n --"
    timeout 5 ros2 lifecycle get "$n" 2>&1
  done
  echo
  echo "== action list =="
  timeout 5 ros2 action list 2>&1
  echo
  echo "== topic list =="
  timeout 5 ros2 topic list 2>&1
} > "$OUT" 2>&1

echo "诊断结果已写入 $OUT  (宿主机路径: d:\project\具身Agent\ros2_ws\nav_diag.txt)"