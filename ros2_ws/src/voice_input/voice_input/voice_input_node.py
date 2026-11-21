"""voice_input_node：轮询宿主↔容器共享卷桥接文件，将宿主 ASR 结果发布到 /voice_text。

协议（共享卷 /ros2_ws/voice_bridge）：
  宿主 ASR 脚本每句写唯一文件  inbox/cmd_<seq>.json = {"seq": <int>, "text": "<中文指令>"}
  本节点扫描新文件，把 seq 更新的 text 发布到 /voice_text；处理后将文件改名 .done 标记。
"""
import glob
import json
import os

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

BRIDGE = os.environ.get("VOICE_BRIDGE", "/ros2_ws/voice_bridge")
INBOX = os.path.join(BRIDGE, "inbox")
PATTERN = os.path.join(INBOX, "cmd_*.json")
POLL_PERIOD = 0.2


class VoiceInputNode(Node):
    def __init__(self):
        super().__init__("voice_input_node")
        self._pub = self.create_publisher(String, "/voice_text", 10)
        self._last_seq = -1
        self.create_timer(POLL_PERIOD, self._poll)
        self.get_logger().info(f"voice_input_node 就绪，轮询 {PATTERN}")

    def _poll(self):
        try:
            files = sorted(glob.glob(PATTERN))
        except Exception:
            return
        for path in files:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                # 宿主写入瞬间可能读到半截 JSON，忽略（下一拍重读）
                continue
            seq = data.get("seq", -1)
            text = (data.get("text") or "").strip()
            if seq <= self._last_seq:
                self._mark_done(path)
                continue
            self._last_seq = seq
            if text:
                self.get_logger().info(f"宿主语音→ /voice_text: {text}")
                self._pub.publish(String(data=text))
            self._mark_done(path)

    def _mark_done(self, path):
        # 进程内处理完成后改名 .done，避免下一轮重复发布
        try:
            os.rename(path, path + ".done")
        except Exception:
            pass


def main():
    rclpy.init()
    node = VoiceInputNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()