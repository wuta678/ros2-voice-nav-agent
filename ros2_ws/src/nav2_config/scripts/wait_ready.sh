#!/usr/bin/env bash
# 等待迭代1 服务/话题就绪并列出关键项；可传超时秒（默认 90）
set +u; source /opt/ros/humble/setup.bash; [ -f /ros2_ws/install/setup.bash ] && source /ros2_ws/install/setup.bash; set -u
export AMENT_PREFIX_PATH="/ros2_ws/install:$AMENT_PREFIX_PATH"
export FASTRTPS_DEFAULT_PROFILES_FILE=/ros2_ws/install/share/nav2_config/params/shm_fastdds.xml
TIMEOUT="${1:-90}"

need_svc=(rag_query)
need_topic=(voice_text llm_response navigate_to)

for i in $(seq 1 "$TIMEOUT"); do
  svc_ready=1
  for s in "${need_svc[@]}"; do
    ros2 service list 2>/dev/null | grep -q "$s" || { svc_ready=0; break; }
  done
  tp_ready=1
  for t in "${need_topic[@]}"; do
    ros2 topic list 2>/dev/null | grep -q "$t" || { tp_ready=0; break; }
  done
  if [ "$svc_ready" = 1 ] && [ "$tp_ready" = 1 ]; then
    echo "READY after ${i}s"
    break
  fi
  sleep 1
done

echo "== services =="; ros2 service list 2>/dev/null | grep -iE 'rag_query|llm_agent' || echo none
echo "== topics =="; ros2 topic list 2>/dev/null | grep -iE 'voice_text|llm_response|navigate_to' || echo none
echo "== nodes =="; ros2 node list 2>/dev/null | grep -iE 'rag_node|llm_agent|nav_bridge|amcl|controller|map_server' || echo none
echo "== done =="