@echo off
rem 宿主侧语音宿主进程启动器（迭代2 语音闭环）
rem 国内拉取 whisper 权重走 hf-mirror；禁用 xet 走经典 HTTP
set HF_ENDPOINT=https://hf-mirror.com
set HF_HUB_DISABLE_XET=1
"D:\Users\Windows\miniconda3\python.exe" "%~dp0voice_host.py" --model small