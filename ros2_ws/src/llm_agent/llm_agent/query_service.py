"""/llm_agent/query 查询服务：转发 RAG 检索（供二次开发 / 直接调用）。

用途：不经过 LLM 意图判定，直接对知识库做一次 RAG 查询并返回答案。
"""
import rclpy
from rclpy.node import Node

from voice_rag_interfaces.srv import Query


class QueryService(Node):
    def __init__(self):
        super().__init__("query_service")
        self._client_rag = self.create_client(Query, "/rag_query")
        self.srv = self.create_service(Query, "/llm_agent/query", self._on_query)

    def _on_query(self, req, resp):
        if not self._client_rag.wait_for_service(timeout_sec=2.0):
            resp.success = False
            resp.answer = "RAG 服务未就绪"
            resp.source = ""
            return resp
        fut = self._client_rag.call_async(Query.Request(text=req.text))
        rclpy.spin_until_future_complete(self, fut, timeout_sec=10.0)
        if fut.result() is None:
            resp.success = False
            resp.answer = "RAG 服务超时"
            resp.source = ""
            return resp
        r = fut.result()
        resp.success = r.success
        resp.answer = r.answer
        resp.source = r.source
        return resp


def main():
    rclpy.init()
    node = QueryService()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()