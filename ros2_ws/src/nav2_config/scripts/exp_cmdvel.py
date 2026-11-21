#!/usr/bin/env python3
"""受控速度实验 v2（create_timer 事件循环，规避 rate.sleep/spin_once 死锁）。

用法: python3 exp_cmdvel.py <linear.x> <angular.z> <duration_s>
同时:
  1) 每 0.1s 发布 /cmd_vel 指定速度到截止墙钟时刻，结束后发零速。
  2) 每 0.2s 采样 /odom 位姿+twist 与 /clock 的 sim 秒，对比墙钟算位移/RTF。
判定:
  - odom 位移≈0 且实际 twist.x≈0，RTF≈1  -> 根因A：命令未被车体物理执行。
  - RTF 极低（dSim << dWall）             -> 根因B：sim 时间推进远慢于墙钟。
"""
import sys
import time
import math
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rosgraph_msgs.msg import Clock


class Exp(Node):
    def __init__(self, lin, ang, dur):
        super().__init__('exp_cmdvel')
        self.lin = lin
        self.ang = ang
        self.deadline = time.time() + dur
        self.samples = []                 # (wall, odom_sim, x, y, yaw, lin_twist)
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        odom_qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT,
                              history=HistoryPolicy.KEEP_LAST)
        clock_qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT,
                               history=HistoryPolicy.KEEP_LAST)
        self.create_subscription(Odometry, '/odom', self.odom_cb, odom_qos)
        self.create_subscription(Clock, '/clock', self.clock_cb, clock_qos)
        self.pose = None
        self.odo_twist = None
        self.sim_sec = None
        self.sent = 0
        self.running = True
        self.clock_timer = self.create_timer(0.1, self.tick)

    def odom_cb(self, msg):
        if self.running:
            self.pose = msg.pose.pose
            self.odo_twist = msg.twist.twist
            self.odom_sim = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9

    def clock_cb(self, msg):
        self.sim_sec = msg.clock.sec + msg.clock.nanosec * 1e-9

    @staticmethod
    def yaw(q):
        return math.atan2(2.0 * (q.w * q.z + q.x * q.y),
                          1.0 - 2.0 * (q.y * q.y + q.z * q.z))

    def tick(self):
        now_w = time.time()
        if not self.running:
            return
        if now_w < self.deadline:
            tw = Twist(); tw.linear.x = self.lin; tw.angular.z = self.ang
            self.cmd_pub.publish(tw)
            self.sent += 1
            if self.pose is not None:
                self.samples.append((now_w, self.odom_sim, self.pose.position.x,
                                     self.pose.position.y, self.yaw(self.pose.orientation),
                                     self.odo_twist.linear.x if self.odo_twist else math.nan))
        else:
            self.cmd_pub.publish(Twist())     # 零速
            self.running = False
            self.report()
            rclpy.shutdown()

    def report(self):
        if not self.samples:
            print('RESULT: NO_ODOM_SAMPLES', flush=True)
            return
        w0, s0, x0, y0, yw0, _ = self.samples[0]
        w1, s1, x1, y1, yw1, act = self.samples[-1]
        wall_dt = w1 - w0
        sim_dt = s1 - s0 if s0 is not None and s1 is not None else math.nan
        rtf = sim_dt / wall_dt if wall_dt > 0 and not math.isnan(sim_dt) else math.nan
        dist = math.hypot(x1 - x0, y1 - y0)
        dyaw = yw1 - yw0
        print(f'RESULT wall_dt={wall_dt:.3f}s odom_sim_dt={sim_dt:.3f}s RTF(odom_stamp)={rtf:.3f}', flush=True)
        print(f'RESULT odom_disp=({x1-x0:.4f},{y1-y0:.4f}) dist={dist:.4f}m dyaw={dyaw:.4f}rad', flush=True)
        print(f'RESULT target_lin={self.lin:.3f} actual_twist_lin={act:.4f}', flush=True)
        print(f'RESULT cmd_msgs_sent={self.sent} samples={len(self.samples)}', flush=True)


def main():
    lin = float(sys.argv[1]) if len(sys.argv) > 1 else 0.3
    ang = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    dur = float(sys.argv[3]) if len(sys.argv) > 3 else 5.0

    rclpy.init()
    node = Exp(lin, ang, dur)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.running = False
    finally:
        node.destroy_node()


if __name__ == '__main__':
    main()