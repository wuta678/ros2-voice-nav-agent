"""迭代1 终端文字入口：向 /voice_text 发指令，监听 /llm_response 打印结果。

用法：ros2 run llm_agent cli
"""
import threading

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class Cli(Node):
    def __init__(self):
        super().__init__("cli")
        self._pub = self.create_publisher(String, "/voice_text", 10)
        self._sub = self.create_subscription(String, "/llm_response", self._on_resp, 10)
        self._printed_lock = threading.Lock()

    def _on_resp(self, msg):
        if msg.data.strip():
            print(f"\n[机器人] {msg.data}", flush=True)
            print("你: ", end="", flush=True)


def main():
    rclpy.init()
    node = Cli()
    t = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    t.start()
    try:
        print("llm_agent 文字终端（退出输入 q）")
        print("你: ", end="", flush=True)
        while True:
            line = input().strip()
            if line.lower() in ("q", "quit", "exit"):
                break
            if line:
                node._pub.publish(String(data=line))
    except (KeyboardInterrupt, EOFError):
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()