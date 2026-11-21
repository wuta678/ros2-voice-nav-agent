#!/usr/bin/env bash
# 迭代1 导航闭环验收：发 /voice_text → 全程监听 /llm_response（多次消息都记录）
set +u
source /opt/ros/humble/setup.bash
[ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash
set -u
export FASTRTPS_DEFAULT_PROFILES_FILE=/ros2_ws/install/share/nav2_config/params/shm_fastdds.xml
Q="${1:-去三号会议室}"
W="${2:-75}"

echo "== 导航闭环: $Q =="
rm -f /tmp/llmresp.txt
timeout "${W}" ros2 topic echo /llm_response 2>/dev/null > /tmp/llmresp.txt &
sleep 3
ros2 topic pub /voice_text std_msgs/msg/String "{data: '$Q'}" --once 2>/dev/null
echo "(已发布指令，等待导航结果…)"
sleep "${W}"
echo "--- /llm_response 全部输出 ---"
cat /tmp/llmresp.txt 2>/dev/null || echo "(无响应)"