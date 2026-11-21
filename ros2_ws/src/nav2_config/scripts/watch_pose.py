#!/usr/bin/env python3
"""观测：车当前是否在缓慢滑移/自转，直行命令下轮子是否转。打印 /wheel_states 或 junk。
用法: python3 watch_pose.py
用 /odom + /joint_states 观察轮速确认驱动执行"""
import time, math
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from sensor_msgs.msg import JointState

class W(Node):
    def __init__(self):
        super().__init__('watch_pose')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        q = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT, history=HistoryPolicy.KEEP_LAST)
        self.create_subscription(Odometry, '/odom', self.odom_cb, q)
        self.create_subscription(JointState, '/joint_states', self.js_cb, q)
        self.pose=None; self.js=None; self.last=None
    @staticmethod
    def yaw(q): return math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
    def odom_cb(self,m):
        self.pose=m.pose.pose; self.tw=m.twist.twist
        if getattr(self,'_p',None) is None:
            self._p = (m.header.stamp.sec, m.pose.pose.position.x, m.pose.pose.position.y,
                       m.pose.pose.position.z, self.yaw(m.pose.pose.orientation)); print('POS3D', self._p, flush=True)
    def js_cb(self,m):
        d=dict(zip(m.name,m.velocity))
        if 'left_wheel_joint' in d: self.js=d['left_wheel_joint']
    def run(self):
        t0=time.time()
        while self.pose is None and time.time()-t0<20: rclpy.spin_once(self,timeout_sec=0.2)
        # 先 2s 零命令观测滑移
        print('observe drift (no cmd) 2s', flush=True)
        end=time.time()+2.0
        while time.time()<end: self.pub.publish(Twist()); rclpy.spin_once(self,timeout_sec=0.05)
        print('drift: pos=(%.3f,%.3f) tw_lin=%.3f jsvel=%.3f'%(
            self.pose.position.x,self.pose.position.y,getattr(self,'tw').linear.x,self.js or -1), flush=True)
        # 直行 0.3 命令 3s
        print('cmd 0.3 straight 3s', flush=True)
        end=time.time()+3.0
        while time.time()<end:
            tw=Twist(); tw.linear.x=0.3; self.pub.publish(tw); rclpy.spin_once(self,timeout_sec=0.05)
        self.pub.publish(Twist())
        print('cmd:  pos=(%.3f,%.3f) tw_lin=%.3f jsvel=%.3f'%(
            self.pose.position.x,self.pose.position.y,self.tw.linear.x,self.js or -1), flush=True)
        # 纯旋转命令 2s
        end=time.time()+2.0
        while time.time()<end:
            tw=Twist(); tw.angular.z=0.5; self.pub.publish(tw); rclpy.spin_once(self,timeout_sec=0.05)
        self.pub.publish(Twist())
        print('rot:  pos=(%.3f,%.3f) tw_ang=%.3f jsvel=%.3f'%(
            self.pose.position.x,self.pose.position.y,self.tw.angular.z,self.js or -1), flush=True)

rclpy.init(); n=W()
try: n.run()
finally: n.destroy_node()