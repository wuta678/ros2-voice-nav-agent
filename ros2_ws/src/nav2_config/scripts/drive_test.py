#!/usr/bin/env python3
"""直行测试：发 2s 0.3m/s 直线，采样 odom 位移，确认车体物理执行与方向。"""
import time, math
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

class T(Node):
    def __init__(self):
        super().__init__('drive_test')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        q = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT, history=HistoryPolicy.KEEP_LAST)
        self.create_subscription(Odometry, '/odom', self.cb, q)
        self.pose=None; self.samples=[]
    def cb(self,m): self.pose=m.pose.pose; self.samples.append((time.time(), m.pose.pose.position.x, m.pose.pose.position.y, self.yaw(m.pose.pose.orientation)))
    @staticmethod
    def yaw(q): return math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
    def run(self):
        t0=time.time()
        while self.pose is None and time.time()-t0<20:
            rclpy.spin_once(self, timeout_sec=0.2)
        if self.pose is None: print("FAIL no odom"); return
        x0,y0=self.pose.position.x,self.pose.position.y; y0a=self.yaw(self.pose.orientation)
        print(f"START pos=({x0:.3f},{y0:.3f}) yaw={y0a:.3f}", flush=True)
        end=time.time()+2.0
        while time.time()<end:
            tw=Twist(); tw.linear.x=0.3
            self.pub.publish(tw); rclpy.spin_once(self, timeout_sec=0.05)
        self.pub.publish(Twist())
        # 再采 1s 看稳
        end2=time.time()+1.0
        while time.time()<end2: rclpy.spin_once(self, timeout_sec=0.1)
        dx=self.pose.position.x-x0; dy=self.pose.position.y-y0
        print(f"END  pos=({self.pose.position.x:.3f},{self.pose.position.y:.3f}) disp=({dx:.3f},{dy:.3f}) dist={math.hypot(dx,dy):.3f} dyaw={self.yaw(self.pose.orientation)-y0a:.3f}", flush=True)

rclpy.init(); n=T()
try: n.run()
finally: n.destroy_node()