#!/usr/bin/env bash
# 迭代0：自动验收 - 差速小车在 Gazebo 中加载，且关键话题存在（T01）
# 验收项：
#   - robot_description / robot_gazebo 构建通过
#   - Gazebo 启动，小车生成
#   - 存在 /scan、/odom、/cmd_vel 话题，/tf 正常
set -eo pipefail

cd "$(dirname "$0")/../ros2_ws"

set +u
source /opt/ros/humble/setup.bash
if [ -f install/setup.bash ]; then
  source install/setup.bash
fi
set -u

echo "[1/4] 构建功能包"
# 普通 install（非 symlink），避免 Windows 挂载卷上 symlink 失效导致 ament_index 缺失
colcon build --merge-install --packages-select robot_description robot_gazebo

set +u
source install/setup.bash
set -u

echo "[2/4] 启动仿真（后台）"
ros2 launch robot_gazebo spawn.launch.py > /tmp/sim.log 2>&1 &
SIM_PID=$!
trap 'kill $SIM_PID 2>/dev/null || true' EXIT

echo "[3/4] 等待话题就绪（约 20s）"
for i in $(seq 1 20); do
  TOPICS=$(ros2 topic list 2>/dev/null)
  if echo "$TOPICS" | grep -q "/scan" && echo "$TOPICS" | grep -q "/odom"; then
    break
  fi
  sleep 1
done

echo "[4/4] 校验关键话题"
for t in /scan /odom /cmd_vel /tf /tf_static; do
  if echo "$TOPICS" | grep -q "^${t}$"; then
    echo "  OK   $t"
  else
    echo "  FAIL $t 未发现"
    exit 1
  fi
done

echo "==> T01 验收通过"
kill $SIM_PID 2>/dev/null || true