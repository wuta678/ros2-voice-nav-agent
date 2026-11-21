#!/usr/bin/env python3
"""手动激活 slam_toolbox 并轮询 /map 输出（绕开 lifecycle_manager 服务发现不可靠）。

生命周期 Transition 枚举(lifecycle_msgs/Transition):
  TRANSITION_CONFIGURE=1, TRANSITION_CLEANUP=2, TRANSITION_ACTIVATE=3,
  TRANSITION_DEACTIVATE=4, TRANSITION_UNCONFIGURED_SHUTDOWN=5,
  TRANSITION_INACTIVE_SHUTDOWN=6, TRANSITION_ACTIVE_SHUTDOWN=7, TRANSITION_DESTROY=8
"""
import time
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from lifecycle_msgs.srv import GetState, ChangeState
from rosgraph_msgs.msg import Clock
from nav_msgs.msg import OccupancyGrid, Odometry
from sensor_msgs.msg import LaserScan
from tf2_msgs.msg import TFMessage


class Act(Node):
    def __init__(self):
        super().__init__('activate_slam')
        be = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT,
                        history=HistoryPolicy.KEEP_LAST)
        self.clk = None
        self.scan = None
        self.odom = None
        self.map_cnt = 0
        self.tf_map_odom = False
        self.create_subscription(Clock, '/clock', lambda m: setattr(self, 'clk', m), be)
        self.create_subscription(LaserScan, '/scan', self.scan_cb, be)
        self.create_subscription(Odometry, '/odom', self.odom_cb, be)
        self.create_subscription(OccupancyGrid, '/map', self.map_cb, be)
        self.create_subscription(TFMessage, '/tf', self.tf_cb, be)
        self.gs = self.create_client(GetState, '/slam_toolbox/get_state')
        self.cs = self.create_client(ChangeState, '/slam_toolbox/change_state')
        self.phase = 'discover'

    def scan_cb(self, m): self.scan = m.header.stamp.sec + m.header.stamp.nanosec*1e-9
    def odom_cb(self, m): self.odom = m.header.stamp.sec + m.header.stamp.nanosec*1e-9
    def map_cb(self, m):
        self.map_cnt += 1
        if self.map_cnt <= 3:
            print('ACT map#%d w=%d h=%d origin=(%.3f,%.3f)' % (
                self.map_cnt, m.info.width, m.info.height,
                m.info.origin.position.x, m.info.origin.position.y), flush=True)
    def tf_cb(self, m):
        for t in m.transforms:
            if t.header.frame_id == 'map' and t.child_frame_id == 'odom':
                self.tf_map_odom = True

    def call_state(self, trans_id):
        """发送一次生命周期 Transition 动作，返回 'ok'/'fail'/'not_ready'"""
        if not self.cs.service_is_ready():
            return 'not_ready'
        req = ChangeState.Request(); req.transition.id = trans_id
        fut = self.cs.call_async(req)
        rclpy.spin_until_future_complete(self, fut, timeout_sec=8.0)
        if fut.done() and fut.result().success:
            return 'ok'
        return 'fail'

    def go_active(self):
        """unconfigured -> configure(1) -> activate(3)"""
        r = self.call_state(1)  # TRANSITION_CONFIGURE
        print('ACT configure -> %s' % r, flush=True)
        r = self.call_state(3)  # TRANSITION_ACTIVATE
        print('ACT activate -> %s' % r, flush=True)
        # 确认状态
        fut = self.gs.call_async(GetState.Request())
        rclpy.spin_until_future_complete(self, fut, timeout_sec=8.0)
        if fut.done():
            print('ACT end_state=%s label=%s map_cnt=%d' % (
                fut.result().current_state.id, fut.result().current_state.label, self.map_cnt), flush=True)

    def tick(self):
        if self.phase == 'discover':
            if self.clk is not None and self.scan is not None and self.odom is not None:
                print('ACT clk=%d scan=%.1f odom=%.1f' % (
                    self.clk.clock.sec, self.scan, self.odom), flush=True)
                self.phase = 'get_state'
        elif self.phase == 'get_state':
            if self.gs.service_is_ready():
                fut = self.gs.call_async(GetState.Request())
                rclpy.spin_until_future_complete(self, fut, timeout_sec=8.0)
                if fut.done():
                    s = fut.result().current_state
                    print('ACT cur_state id=%s label=%s' % (s.id, s.label), flush=True)
                    if s.id != 2:  # 非 active
                        self.go_active()
                    self.phase = 'watch'
                else:
                    print('ACT get_state TIMEOUT', flush=True)
            else:
                print('ACT get_state NOT_READY', flush=True)
        elif self.phase == 'watch':
            print('ACT watch map_cnt=%d tf_map_odom=%s' % (self.map_cnt, self.tf_map_odom), flush=True)


def main():
    rclpy.init()
    n = Act()
    n.create_timer(2.0, n.tick)
    deadline = time.time() + 60
    try:
        while time.time() < deadline:
            rclpy.spin_once(n, timeout_sec=0.5)
    finally:
        n.destroy_node()
        if rclpy.ok(): rclpy.shutdown()


if __name__ == '__main__':
    main()