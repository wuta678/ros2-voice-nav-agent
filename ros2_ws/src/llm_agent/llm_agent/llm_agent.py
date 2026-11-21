"""llm_agent 主节点：订阅 /voice_text，用 Ollama Function Calling 区分意图。

- query_knowledge → 调 rag_node 的 /rag_query 服务 → 结果发 /llm_response
- navigate_to     → 发布 NavigateTo(location_name) 到 nav_bridge（由 nav_bridge 解析坐标）
- 其它           → LLM 直接文字回复 → /llm_response
"""
import os
import threading
import time

import ollama
import rclpy
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from std_msgs.msg import String

from voice_rag_interfaces.msg import NavigateTo
from voice_rag_interfaces.srv import Query

DEFAULT_OLLAMA_HOST = "http://host.docker.internal:11434"
MODEL = "qwen2.5:3b"
UNHEARD_INTERVAL = 3.0  # 未听清提示的最小间隔（秒），防止静默帧反复触发

SYSTEM_PROMPT = (
    "你是机房移动服务机器人助手。请判断用户意图："
    "①若涉及设备知识/安全/维护类问题，调用 query_knowledge 工具检索知识库；"
    "②若用户要求导航到某地点/会议室/点位/大厅，调用 navigate_to 工具，参数 location 填地点名（如 三号会议室）；"
    "③否则直接用中文简短回答。"
)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "query_knowledge",
            "description": "查询设备维护知识库，回答设备/安全/维护相关问题",
            "parameters": {
                "type": "object",
                "properties": {"question": {"type": "string", "description": "要查询的问题"}},
                "required": ["question"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "navigate_to",
            "description": "导航机器人到指定地点（会议室/点位/大厅等）",
            "parameters": {
                "type": "object",
                "properties": {"location": {"type": "string", "description": "目标地点名，如 三号会议室"}},
                "required": ["location"],
            },
        },
    },
]


class LlmAgent(Node):
    def __init__(self):
        super().__init__("llm_agent")
        self._ollama = ollama.Client(host=os.environ.get("OLLAMA_HOST", DEFAULT_OLLAMA_HOST))
        self._pub_response = self.create_publisher(String, "/llm_response", 10)
        self._pub_nav = self.create_publisher(NavigateTo, "/navigate_to", 10)
        self._client_query = self.create_client(Query, "/rag_query")
        self._last_unheard = 0.0  # 未听清语音提示的节流时间戳
        self.sub = self.create_subscription(String, "/voice_text", self._on_voice, 10)
        self.get_logger().info("llm_agent 就绪（Ollama 经环境 OLLAMA_HOST）")

    def _publish(self, text):
        if text:
            self._pub_response.publish(String(data=text))

    def _call_query_knowledge(self, question):
        try:
            # Client.call() 为阻塞式且无超时参数；节点用 MultiThreadedExecutor 运行，
            # 故在专用 worker 线程内调用时，其它 executor 线程仍会处理 service 响应。
            resp = self._client_query.call(Query.Request(text=question))
        except Exception as e:
            return f"[查询失败] RAG 调用异常：{e}"
        if resp is None:
            return "[查询失败] RAG 服务超时"
        return resp.answer if resp.success else f"[未检索到] {resp.answer}"

    def _call_navigate(self, location):
        msg = NavigateTo()
        msg.location_name = location
        msg.x = msg.y = msg.yaw = 0.0
        msg.description = "由 llm_agent 意图解析，坐标由 nav_bridge 回填"
        self._pub_nav.publish(msg)
        self._publish(f"正在前往{location}…")

    def _on_voice(self, msg):
        text = (msg.data or "").strip()
        if not text:
            # 未听清（ASR 空/空白）：仅在距上次提示足够久后播报一次，避免被静默帧刷屏
            now = time.monotonic()
            if now - self._last_unheard >= UNHEARD_INTERVAL:
                self._last_unheard = now
                self.get_logger().info("未听清（空输入），提示请再说一遍")
                self._publish("抱歉，我没听清，请再说一遍。")
            return
        self.get_logger().info(f"收到指令: {text}")
        # 在独立线程处理：阻塞式 service call 不应占用单线程 executor。
        threading.Thread(target=self._handle_voice, args=(text,), daemon=True).start()

    def _handle_voice(self, text):
        try:
            once = self._ollama.chat(
                model=MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": text},
                ],
                tools=TOOLS,
            )
        except Exception as e:
            self.get_logger().error(f"LLM 调用失败: {e}")
            self._publish(f"[错误] LLM 调用失败：{e}")
            return
        tool_calls = (once.get("message") or {}).get("tool_calls") or []
        if tool_calls:
            for tc in tool_calls:
                fn = tc.get("function") or {}
                name = fn.get("name")
                args = fn.get("arguments") or {}
                if name == "query_knowledge":
                    answer = self._call_query_knowledge(args.get("question", text))
                    self._publish(answer)
                elif name == "navigate_to":
                    self._call_navigate(args.get("location", ""))
        else:
            self._publish((once.get("message") or {}).get("content", ""))


def main():
    rclpy.init()
    node = LlmAgent()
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