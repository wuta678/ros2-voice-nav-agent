#!/bin/bash
# 干净停掉旧仿真栈（gzserver/gzclient/slam 等），为重启加载新模型腾出环境。
set -eo pipefail
pkill -9 gzserver 2>/dev/null || true
pkill -9 gzclient 2>/dev/null || true
pkill -9 iodom 2>/dev/null || true
sleep 2
echo "remaining gz: $(ps -C gzserver -C gzclient -o comm= 2>/dev/null | wc -l)"