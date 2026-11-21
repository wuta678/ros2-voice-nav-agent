#!/usr/bin/env python3
"""探测 /slam_toolbox/get_state 服务与 TF 树（绕开 ros2 CLI daemon 干扰）。"""
import time
import math
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from lifecycle_msgs.srv import GetState
from rosgraph_msgs.msg import Clock
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan


class Probe(Node):
    def __init__(self):
        super().__init__('probe_lc')
        qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT,
                         history=HistoryPolicy.KEEP_LAST)
        self.clk = None
        self.odom = None
        self.scan = None
        self.create_subscription(Clock, '/clock', lambda m: setattr(self, 'clk', m), qos)
        self.create_subscription(Odometry, '/odom', self.odom_cb, qos)
        self.create_subscription(LaserScan, '/scan', self.scan_cb, qos)
        self.cli = self.create_client(GetState, '/slam_toolbox/get_state')
        self.done = False

    def odom_cb(self, m):
        if self.odom is None:
            self.odom = (m.header.stamp.sec + m.header.stamp.nanosec * 1e-9,
                         m.pose.pose.position.x, m.pose.pose.position.y,
                         m.header.frame_id, m.child_frame_id)

    def scan_cb(self, m):
        if self.scan is None:
            self.scan = (m.header.stamp.sec + m.header.stamp.nanosec * 1e-9,
                         m.header.frame_id)

    def tick(self):
        if self.done:
            return
        if self.clk is not None:
            print(f'PROBE clock={self.clk.clock.sec}.{self.clk.clock.nanosec:09d}', flush=True)
        if self.odom is not None:
            print(f'PROBE odom={self.odom}', flush=True)
        if self.scan is not None:
            print(f'PROBE scan={self.scan}', flush=True)
        if self.cli.service_is_ready():
            req = GetState.Request()
            fut = self.cli.call_async(req)
            try:
                rclpy.spin_until_future_complete(self, fut, timeout_sec=5.0)
                if fut.done():
                    print(f'PROBE get_state OK state={fut.result().current_state.id} '
                          f'label={fut.result().current_state.label}', flush=True)
                else:
                    print('PROBE get_state TIMEOUT (server not responding)', flush=True)
            except Exception as e:
                print(f'PROBE get_state EXC {e}', flush=True)
            self.done = True
        else:
            print('PROBE get_state NOT_READY (service not discovered)', flush=True)


def main():
    rclpy.init()
    n = Probe()
    t = n.create_timer(2.0, n.tick)
    deadline = time.time() + 25
    try:
        while time.time() < deadline and not n.done:
            rclpy.spin_once(n, timeout_sec=0.5)
    finally:
        n.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
