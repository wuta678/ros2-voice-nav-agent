#!/usr/bin/env python3
"""终判：发高持续角速度，读 left_wheel_joint position 累积量与车 yaw 变化。
分立判断：position 累积->轮真的转；仅 yaw 变->车在转；两者都不变->diff_drive 未驱动轮。
"""
import time, math
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from sensor_msgs.msg import JointState

class D(Node):
    def __init__(self):
        super().__init__('wheel_probe')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        q = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT, history=HistoryPolicy.KEEP_LAST)
        self.create_subscription(Odometry, '/odom', self.o, q)
        self.create_subscription(JointState, '/joint_states', self.j, q)
        self.pose=None; self.jp={}
    def o(self,m): self.pose=m.pose.pose
    @staticmethod
    def yaw(q): return math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
    def j(self,m):
        for n,p,v in zip(m.name,m.position,m.velocity): self.jp[n]=(p,v)
    def run(self):
        t0=time.time()
        while self.pose is None and time.time()-t0<15: rclpy.spin_once(self,timeout_sec=0.2)
        if self.pose is None: print('FAIL'); return
        y0=self.yaw(self.pose.orientation)
        s0=self.jp.get('left_wheel_joint',(0,0))[0]
        print('BEFORE yaw=%.3f left_pos=%.3f joints=%s'%(y0,s0,list(self.jp.keys())[:4]), flush=True)
        end=time.time()+4.0
        while time.time()<end:
            tw=Twist(); tw.angular.z=1.0; self.pub.publish(tw); rclpy.spin_once(self,timeout_sec=0.05)
        self.pub.publish(Twist())
        y1=self.yaw(self.pose.orientation); s1=self.jp.get('left_wheel_joint',(0,0))[0]
        print('AFTER yaw=%.3f dYaw=%.3f left_pos=%.3f dPos=%.3f'%(y1,y1-y0,s1,s1-s0), flush=True)

rclpy.init(); n=D()
try: n.run()
finally: n.destroy_node()