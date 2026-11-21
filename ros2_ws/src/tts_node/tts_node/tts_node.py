"""tts_node：订阅 /llm_response，用 Edge-TTS 合成中文语音，写入共享卷 outbox 供宿主播放。

协议（共享卷 /ros2_ws/voice_bridge/outbox）：
  生成  tts_<seq>.wav  —— 宿主播放器轮询并删除。
先用工作线程隔离阻塞式 TTS 调用，避免占用 ROS executor。
asyncio 说明：edge_tts.Communicate.save 返回协程，必须 asyncio.run 等待。
"""
import asyncio
import os
import threading

import rclpy
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from std_msgs.msg import String

BRIDGE = os.environ.get("VOICE_BRIDGE", "/ros2_ws/voice_bridge")
OUTBOX = os.path.join(BRIDGE, "outbox")

try:
    import edge_tts
    _HAS_EDGE_TTS = True
except Exception:  # pragma: no cover
    _HAS_EDGE_TTS = False

try:
    import soundfile as sf
    _HAS_SF = True
except Exception:  # pragma: no cover
    _HAS_SF = False

VOICE = os.environ.get("TTS_VOICE", "zh-CN-XiaoxiaoNeural")


class TtsNode(Node):
    def __init__(self):
        super().__init__("tts_node")
        self._seq = 0
        os.makedirs(OUTBOX, exist_ok=True)
        self.sub = self.create_subscription(String, "/llm_response", self._on_response, 10)
        if not _HAS_EDGE_TTS:
            self.get_logger().error("缺少 edge-tts，请先在容器内安装：pip3 install edge-tts soundfile")
        elif not _HAS_SF:
            self.get_logger().error("缺少 soundfile，请先在容器内安装：pip3 install edge-tts soundfile")
        else:
            self.get_logger().info(f"tts_node 就绪（Edge-TTS 音色 {VOICE}），输出 {OUTBOX}")

    def _on_response(self, msg):
        text = (msg.data or "").strip()
        if not text:
            return
        self.get_logger().info(f"收到答复，开始合成语音: {text[:40]}…")
        threading.Thread(target=self._synth, args=(text,), daemon=True).start()

    def _synth(self, text):
        if not _HAS_EDGE_TTS or not _HAS_SF:
            return
        tmp_mp3 = None
        try:
            self._seq += 1
            out = os.path.join(OUTBOX, f"tts_{self._seq:04d}.wav")
            part = out + ".part"          # 先写临时名，避免宿主读到半写文件
            tmp_mp3 = os.path.join(OUTBOX, f"tts_{self._seq:04d}.tmp.mp3")
            # Edge-TTS 网络合成 → 临时 mp3（Communicate.save 是协程，需 asyncio.run）
            communicate = edge_tts.Communicate(text, VOICE)
            asyncio.run(communicate.save(tmp_mp3))
            # 用 soundfile(libsndfile) 解码为 WAV，宿主 stdlib 可直接读取播放（强制单声道）
            data, samplerate = sf.read(tmp_mp3, dtype="float32", always_2d=False)
            if data.ndim > 1:
                data = data.mean(axis=1)
            sf.write(part, data, samplerate, format="WAV", subtype="PCM_16")
            os.replace(part, out)         # 原子落位，宿主只会看到完整 wav
            self.get_logger().info(f"语音已写入 {out}（{samplerate}Hz，宿主将播放）")
        except Exception as e:
            self.get_logger().error(f"Edge-TTS 合成/解码失败: {e}")
        finally:
            try:
                if tmp_mp3 and os.path.exists(tmp_mp3):
                    os.remove(tmp_mp3)
                if os.path.exists(part):
                    os.remove(part)
            except Exception:
                pass


def main():
    rclpy.init()
    node = TtsNode()
    executor = MultiThreadedExecutor(num_threads=4)
    try:
        executor.add_node(node)
        executor.spin()
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()