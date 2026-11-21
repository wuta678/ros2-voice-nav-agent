#!/usr/bin/env bash
# 迭代1 联调验证：RAG 服务 / 问答 / 导航
set +u; source /opt/ros/humble/setup.bash; [ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash; set -u
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
export FASTRTPS_DEFAULT_PROFILES_FILE=/ros2_ws/install/share/nav2_config/params/shm_fastdds.xml

echo "== 0) 服务/话题清单 =="
timeout 15 ros2 service list 2>/dev/null | grep -iE 'rag_query|llm_agent|navigate' || echo "(无相关服务)"
timeout 15 ros2 topic list 2>/dev/null | grep -iE 'voice_text|llm_response|navigate_to' || echo "(无相关话题)"

echo "== 1) RAG 检索（/rag_query） =="
timeout 40 ros2 service call /rag_query voice_rag_interfaces/srv/Query "{text: '设备报警怎么处理'}" 2>&1 | grep -iE 'answer|success|source' | head -8

echo "== 2) 文字问答闭环（发 /voice_text，监听 /llm_response 2s） =="
( timeout 3 ros2 topic echo /llm_response --once > /tmp/resp.txt 2>/dev/null & )
sleep 1
timeout 30 ros2 topic pub /voice_text std_msgs/msg/String "{data: '设备报警怎么处理'}" --once 2>/dev/null
sleep 4
echo "--- llm_response ---"; cat /tmp/resp.txt 2>/dev/null || echo "(无响应)"

echo "== done =="