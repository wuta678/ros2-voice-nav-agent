#!/usr/bin/env bash
# 迭代2 联调重启：清理旧节点后重新拉起 bringup（后台）。
set -u
for p in '[r]ag_node' '[l]lm_agent' '[n]av_bridge' '[v]oice_input_node' '[t]ts_node' '[a]mcl' '[m]ap_server' '[c]ontroller_server' '[n]avigation.launch' '[b]ringup.launch' '[g]zserver' '[g]zclient' '[r]obot_state_publisher' '[d]iff_drive' '[l]aser_scan' '[j]oint_state_publisher'; do
  pkill -f "$p" 2>/dev/null
done
sleep 3
echo "== 旧节点已清理 =="