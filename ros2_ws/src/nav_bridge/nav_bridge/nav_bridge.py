"""nav_bridge 主节点：订阅 /navigate_to → 地点名解析为坐标 → 调 Nav2 NavigateToPose → 反馈 /llm_response。

常驻化重构：不再每次临时拉起 send_goal.py 子进程，而是持有一个惰性初始化的
BasicNavigator 单例（动作客户端常驻、仅首次建立连接），消除冷启动开销。

线程/Executor 语义（关键）：
  - BasicNavigator 内部全部用 rclpy.spin_until_future_complete(self,...) 处理回调，
    走的是 rclpy【全局默认 executor】。
  - 因此本节点绝不能用 rclpy.spin（它同样占用全局默认 executor，会与 BasicNavigator
    并发 spin 冲突 → "generator already executing"）。
  - 方案：main() 用【自有 MultiThreadedExecutor 实例】spin 本节点，把全局默认
    executor 留给 nav 工作线程里的 BasicNavigator 独占使用。
  - 导航执行放独立线程 + 忙闲锁，串行化目标请求，避免多个 goToPose 交叠。
"""
import math
import threading
import time

import rclpy
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import PoseStamped

from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

from voice_rag_interfaces.msg import NavigateTo

from .locations import resolve_location

_nav_lock = threading.Lock()
_nav_singleton = None


def _get_navigator():
    """惰性创建 BasicNavigator 单例（进程内常驻，动作客户端只建一次）。"""
    global _nav_singleton
    if _nav_singleton is None:
        _nav_singleton = BasicNavigator()
    return _nav_singleton


class NavBridge(Node):
    def __init__(self):
        super().__init__("nav_bridge")
        self._pub_response = self.create_publisher(String, "/llm_response", 10)
        self.sub = self.create_subscription(NavigateTo, "/navigate_to", self._on_navigate, 10)
        self.get_logger().info("nav_bridge 就绪（常驻 BasicNavigator 模式）")

    def _reply(self, text):
        self._pub_response.publish(String(data=text))

    def _on_navigate(self, msg):
        loc = resolve_location(msg.location_name)
        if loc is None:
            self.get_logger().warning("未知地点: %s" % msg.location_name)
            self._reply(f"抱歉，不知道地点「{msg.location_name}」，请在已有的会议室/点位/大厅中选择。")
            return
        # 已填入坐标则优先使用，否则用地点表解析值
        if abs(msg.x) + abs(msg.y) > 1e-6:
            x, y, yaw = msg.x, msg.y, msg.yaw
        else:
            x, y, yaw = loc
        self.get_logger().info("导航目标 %s -> (%.2f, %.2f)" % (msg.location_name, x, y))
        threading.Thread(
            target=self._guarded_nav, args=(x, y, yaw, msg.location_name), daemon=True
        ).start()

    def _guarded_nav(self, x, y, yaw, name):
        # 忙闲锁：同一时刻只执行一个导航目标，避免 BasicNavigator 目标交叠
        if not _nav_lock.acquire(blocking=False):
            self._reply("当前正在导航，请稍候再试。")
            return
        try:
            self._run_nav(x, y, yaw, name)
        finally:
            _nav_lock.release()

    def _run_nav(self, x, y, yaw, name):
        try:
            nav = _get_navigator()
            goal = PoseStamped()
            goal.header.frame_id = "map"
            goal.header.stamp = nav.get_clock().now().to_msg()
            goal.pose.position.x = x
            goal.pose.position.y = y
            goal.pose.position.z = 0.0
            goal.pose.orientation.z = math.sin(yaw / 2.0)
            goal.pose.orientation.w = math.cos(yaw / 2.0)
            # goToPose 触发后轮询任务完成；isTaskComplete 内部用全局 executor spin(0.1s)
            nav.goToPose(goal)
            while not nav.isTaskComplete():
                nav.getFeedback()
                time.sleep(0.01)
            result = nav.getResult()
            ok = result == TaskResult.SUCCEEDED
            self._reply(f"已到达「{name}」" if ok else f"导航到「{name}」失败")
        except Exception as e:
            self.get_logger().error("导航执行异常: %s" % e)
            self._reply(f"导航执行出错：{e}")


def main():
    rclpy.init()
    node = NavBridge()
    # 关键：用自有 executor 实例，绕开会被 BasicNavigator 占用的全局默认 executor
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