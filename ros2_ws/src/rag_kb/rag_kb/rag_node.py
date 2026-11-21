"""ROS 节点 rag_node：提供 /rag_query 服务（voice_rag_interfaces/srv/Query）做 RAG 检索。"""
import rclpy
from rclpy.node import Node

from voice_rag_interfaces.srv import Query

from .kb_builder import ensure_built
from .store import RagStore


class RagNode(Node):
    def __init__(self):
        super().__init__("rag_node")
        self.store: RagStore | None = None
        try:
            self.store = ensure_built()
        except Exception as e:  # 构建失败不阻塞节点起立，检索时再报错
            self.get_logger().error(f"RAG 索引初始化失败: {e}")
        self.srv = self.create_service(Query, "/rag_query", self._on_query)

    def _on_query(self, req, resp):
        """RAG 检索：取 Top-k 命中文，拼成答案 + source。"""
        if self.store is None:
            resp.success = False
            resp.answer = "知识库未就绪"
            resp.source = ""
            return resp
        try:
            hits = self.store.query(req.text, k=3)
        except Exception as e:
            resp.success = False
            resp.answer = f"检索失败: {e}"
            resp.source = ""
            return resp
        if not hits:
            resp.success = False
            resp.answer = "未检索到相关知识。"
            resp.source = ""
            return resp
        parts = []
        srcs = []
        for chunk, source, dist in hits:
            srcs.append(source)
            parts.append(f"【{source}】\n{chunk}")
        resp.success = True
        resp.source = ",".join(dict.fromkeys(srcs))
        resp.answer = "\n\n".join(parts)
        return resp


def main():
    rclpy.init()
    node = RagNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()