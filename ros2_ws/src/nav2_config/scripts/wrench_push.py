#!/usr/bin/env python3
"""物理隔离实验：向 diffbot 施加外力(绕x/longitudinal)推车，看 ODE 是否让车移动。
同时发直行 cmd_vel 作对照。若外力能推动而 diff_drive 推不动 => diff_drive 未向轮施矩。"""
import time, struct, subprocess, re
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Wrench, Twist

class W(Node):
    def __init__(self):
        super().__init__('wrench_push')
        # 尝试用 gazebo 新接口：/gazebo/indoor/world_control 或 model/modify
        self.pub_v = self.create_publisher(Twist, '/cmd_vel', 10)
    def run(self):
        # 先测 odom 基线
        from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
        q=QoSProfile(depth=10,reliability=ReliabilityPolicy.BEST_EFFORT,history=HistoryPolicy.KEEP_LAST)
        self.pos=[None]
        from nav_msgs.msg import Odometry
        def cb(m): self.pos[0]=m.pose.pose.position
        self.create_subscription(Odometry,'/odom',cb,q)
        t0=time.time()
        while self.pos[0] is None and time.time()-t0<15:
            rclpy.spin_once(self,timeout_sec=0.2)
        p0=self.pos[0]
        # 阶段1: 纯直行高速 2s
        print('phase1 cmd_vel 0.5 x 2s', flush=True)
        end=time.time()+2.0
        while time.time()<end:
            tw=Twist(); tw.linear.x=0.5; self.pub_v.publish(tw); rclpy.spin_once(self,timeout_sec=0.05)
        self.pub_v.publish(Twist())
        rclpy.spin_once(self,timeout_sec=0.3)
        p1=self.pos[0]
        print('P1 dpos=(%.3f,%.3f)'%(p1.x-p0.x,p1.y-p0.y), flush=True)
        print('(use gz CLI separately to check if chassis moves)', flush=True)

rclpy.init(); n=W()
try: n.run()
finally: n.destroy_node()