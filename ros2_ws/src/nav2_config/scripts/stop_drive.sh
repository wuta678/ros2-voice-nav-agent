#!/usr/bin/env bash
# 安全停止所有 exp_drive/python 建图巡航，避免 pkill -f 自杀。仅保留同名进程处理。
MATCH='exp_drive'
SELF_PID=$$
for p in $(ps -eo pid,args | grep "$MATCH" | grep -v grep | grep -v "$$" | awk '{print $1}'); do
  if [ -n "$p" ] && kill -0 "$p" 2>/dev/null; then
    pcmd=$(tr '\0' ' ' < /proc/$p/cmdline)
    case "$pcmd" in
      *exp_drive*) kill -9 "$p"; echo "killed $p $pcmd";;
    esac
  fi
done
sleep 1
echo "--- remaining ---"
ps -eo pid,args | grep "$MATCH" | grep -v grep || echo "(none)"
exit 0