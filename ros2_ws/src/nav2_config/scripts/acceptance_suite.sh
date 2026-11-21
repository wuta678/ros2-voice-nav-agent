#!/bin/bash
# T02 验收：连跑若干可达目标点，统计 navigation_success_rate。
# pillar_a 已由 (1.0,-1.0) 移至东南角 (1.7,-2.5)，且地图已重建，
# (1.0,-1.4)=三号会议室 的通路已让开，故重新纳入验收点（实测 6/6 可达）。
set +u
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
[ -f /ros2_ws/install/share/nav2_config/params/shm_fastdds.xml ] && export FASTRTPS_DEFAULT_PROFILES_FILE=/ros2_ws/install/share/nav2_config/params/shm_fastdds.xml

# pillar_a 让开后的三号会议室 (1.0,-1.4) 已纳入；可达点共 6 个
GOALS=("2.0 0.5" "2.5 0.0" "2.0 -1.5" "1.5 -2.5" "1.0 0.0" "1.0 -1.4")
PASS=0; TOTAL=${#GOALS[@]}
for g in "${GOALS[@]}"; do
  set -- $g
  echo "===== GOAL ($1,$2) ====="
  OUT=$(python3 /ros2_ws/src/nav2_config/scripts/send_goal.py "$1" "$2" 0.0 2>&1)
  RES=$(echo "$OUT" | grep -E 'Nav2 结果' | tail -1)
  echo "$RES"
  case "$RES" in *succeeded*) PASS=$((PASS+1));; esac
  sleep 2
done
echo "===== SUCCESS $PASS/$TOTAL ====="