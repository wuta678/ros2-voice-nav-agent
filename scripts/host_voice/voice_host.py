#!/usr/bin/env python3
"""voice_host.py —— 宿主端语音闭环（Windows Python）

职责：
  1) ASR：sounddevice 采集麦克风 → 能量 VAD 断句 → faster-whisper 本地识别中文
     → 原子写共享卷 voice_bridge/inbox/next.json ({"seq","text"})
  2) TTS 播放：轮询 voice_bridge/outbox/*.wav → sounddevice 播放 → 删除
  3) 回声门控：TTS 播放期间置 playing 标志，ASR 丢弃该段不触发识别。

设计：音频回调只做 VAD 断句，把语音段放入队列；独立 ASR 工作线程处理（避免阻塞音频）。
运行：python voice_host.py [--model small]
镜像：国内拉取 whisper 权重设 HF_ENDPOINT=https://hf-mirror.com HF_HUB_DISABLE_XET=1
"""
import argparse
import json
import os
import queue
import threading
import time
import wave

import numpy as np
import sounddevice as sd

_BASE = os.path.dirname(__file__)
BRIDGE = os.environ.get(
    "VOICE_BRIDGE",
    os.path.normpath(os.path.join(_BASE, os.pardir, os.pardir, "ros2_ws", "voice_bridge")),
)
INBOX_DIR = os.path.join(BRIDGE, "inbox")
OUTBOX_DIR = os.path.join(BRIDGE, "outbox")
INBOX_JSON = os.path.join(INBOX_DIR, "next.json")

SR = 16000
BLOCK = 1600                 # 音频回调块 100ms
VAD_ON = 0.015               # 说话 RMS 阈值
VAD_OFF = 0.008
SILENCE_SEG = 0.6            # 尾静音秒数判定句末
PRE_ROLL = 0.4               # 说话前置缓冲（秒）
MAX_SEG = 12.0               # 单句最长（秒）
GATE_HOLD = 0.4              # 播放结束后门控迟滞（秒）：覆盖回声尾音+音频管线延迟，防尾回声漏网

_gate = threading.Event()    # True = TTS 播放中（回声门控）
_seg_q = queue.Queue()       # 待识别的语音段


def _load_transcriber(model):
    from faster_whisper import WhisperModel
    return WhisperModel(model, device="cpu", compute_type="int8")


def _transcribe(model, audio):
    segs, _ = model.transcribe(audio, language="zh", beam_size=1, vad_filter=False)
    return "".join(s.text for s in segs).strip()


def _write_inbox(seq, text):
    """每句写唯一文件 cmd_<seq>.json，避免覆盖容器正在读取的文件（Windows 拒绝替换）。"""
    os.makedirs(INBOX_DIR, exist_ok=True)
    tmpp = os.path.join(INBOX_DIR, ".next.tmp.json")
    with open(tmpp, "w", encoding="utf-8") as f:
        json.dump({"seq": seq, "text": text}, f, ensure_ascii=False)
    final = os.path.join(INBOX_DIR, f"cmd_{seq:06d}.json")   # 目标文件尚不存在 → 纯改名无冲突
    os.replace(tmpp, final)


def asr_worker(model):
    """消费队列里的语音段 → 识别 → 写桥接。回声门控开启时丢弃。"""
    seq = 0
    while True:
        seg = _seg_q.get()
        if seg is None or len(seg) < int(SR * 0.25):
            continue
        if _gate.is_set():
            continue                       # TTS 播放中，丢弃这段（回声门控）
        try:
            text = _transcribe(model, seg)
        except Exception as e:
            print(f"[ASR] 识别异常: {e}", flush=True)
            continue
        if not text:
            continue
        print(f"[ASR {time.strftime('%H:%M:%S')}] {text}", flush=True)
        seq += 1
        _write_inbox(seq, text)


def capture_loop(input_device):
    """音频回调：VAD 断句，把语音段交给 ASR 工作线程。"""
    buffer = np.zeros(int(SR * PRE_ROLL), dtype=np.float32)
    in_speech = False
    silence_blocks = 0
    seg_start = 0

    def cb(indata, frames, t, status):
        nonlocal buffer, in_speech, silence_blocks, seg_start
        x = indata[:, 0]
        buffer = np.concatenate([buffer, x])
        if not in_speech:
            cap = int(SR * (PRE_ROLL + 0.3))
            if len(buffer) > cap:
                buffer = buffer[-cap:]
        rms = float(np.sqrt(np.mean(x ** 2))) if x.size else 0.0
        if not in_speech and rms > VAD_ON:
            in_speech = True
            silence_blocks = 0
            seg_start = max(0, len(buffer) - int(SR * PRE_ROLL))
        elif in_speech:
            if rms < VAD_OFF:
                silence_blocks += 1
                if (silence_blocks * (BLOCK / SR) >= SILENCE_SEG) or \
                   ((len(buffer) - seg_start) / SR >= MAX_SEG):
                    seg = buffer[seg_start:]
                    buffer = np.zeros(int(SR * PRE_ROLL), dtype=np.float32)
                    in_speech = False
                    silence_blocks = 0
                    if float(np.sqrt(np.mean(seg ** 2))) >= VAD_OFF:
                        _seg_q.put(seg)    # 非阻塞，交给 worker
            else:
                silence_blocks = 0

    with sd.InputStream(device=input_device, samplerate=SR, channels=1,
                        dtype="float32", blocksize=BLOCK, callback=cb):
        print("[voice_host] 麦克风采集已启动，请说话（回声门控开启）", flush=True)
        try:
            while True:
                time.sleep(0.2)
        except KeyboardInterrupt:
            pass


def _read_wav(path):
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16)
    return (data.astype(np.float32) / 32767.0), sr


def _gate_clear_with_hold():
    """播放结束后维持门控 GATE_HOLD 秒再放开，覆盖回声尾音与音频管线延迟。

    由 play_loop 后台线程调用，阻塞 sleep 不影响 ASR 采集线程。
    """
    time.sleep(GATE_HOLD)
    _gate.clear()


def play_loop(output_device):
    """轮询 outbox/*.wav 播放并删除，播放期间开启回声门控。"""
    os.makedirs(OUTBOX_DIR, exist_ok=True)
    while True:
        try:
            wavs = [p for p in os.listdir(OUTBOX_DIR) if p.endswith(".wav")]
            for name in sorted(wavs):
                path = os.path.join(OUTBOX_DIR, name)
                if name.startswith("_"):
                    try:
                        os.remove(path)
                    except Exception:
                        pass
                    continue
                audio, sr = _read_wav(path)
                _gate.set()
                print(f"[TTS] 播放 {name}", flush=True)
                try:
                    sd.play(audio, sr, device=output_device)
                    sd.wait()
                finally:
                    _gate_clear_with_hold()
                try:
                    os.remove(path)
                except Exception:
                    pass
        except Exception as e:
            print(f"[TTS] 播放循环异常: {e}", flush=True)
        time.sleep(0.2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="small")
    ap.add_argument("--input-dev", type=int, default=None)
    ap.add_argument("--output-dev", type=int, default=None)
    args = ap.parse_args()

    print("[voice_host] 加载本地 Whisper 模型（首次会下载权重）…", flush=True)
    model = _load_transcriber(args.model)
    print("[voice_host] 模型就绪", flush=True)

    os.makedirs(INBOX_DIR, exist_ok=True)
    os.makedirs(OUTBOX_DIR, exist_ok=True)

    threading.Thread(target=asr_worker, args=(model,), daemon=True).start()
    threading.Thread(target=play_loop, args=(args.output_dev,), daemon=True).start()
    try:
        capture_loop(args.input_dev)
    except KeyboardInterrupt:
        pass
    print("[voice_host] 退出", flush=True)


if __name__ == "__main__":
    main()