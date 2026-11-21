#!/usr/bin/env bash
# 问答闭环验证：发 /voice_text → 监听 /llm_response（固定时序，无 $!）
set +u
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
export FASTRTPS_DEFAULT_PROFILES_FILE=/ros2_ws/install/share/nav2_config/params/shm_fastdds.xml
Q="${1:-设备报警怎么处理}"

echo "== 问答: $Q =="
timeout 60 ros2 topic echo /llm_response --once 2>/dev/null > /tmp/llmresp.txt &
sleep 3
ros2 topic pub /voice_text std_msgs/msg/String "{data: '$Q'}" --once 2>/dev/null
sleep 45
echo "--- /llm_response ---"
cat /tmp/llmresp.txt 2>/dev/null || echo "(无响应)"