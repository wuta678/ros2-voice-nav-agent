#!/usr/bin/env python3
"""对比 odom 报称位移 vs gz 实测位姿，验证是否'编码器空转欺骗 odom'。"""
import rclpy, subprocess, re, time, math
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist

def gz_pose():
    out = subprocess.run(['gz','model','-w','indoor','-m','diffbot','-i'],
                         capture_output=True, text=True, timeout=4).stdout
    m = re.search(r'pose \{\s*position \{\s*x: ([-\d.e+]+)\s*y: ([-\d.e+]+)', out)
    return (float(m.group(1)), float(m.group(2))) if m else (None, None)

class T(Node):
    def __init__(self):
        super().__init__('odom_vs_real')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.odom = None
        self.odom_sub = self.create_subscription(Odometry, '/odom', self.cb, 10)
    def cb(self, m):
        self.odom = (m.pose.pose.position.x, m.pose.pose.position.y)

    def run(self):
        rclpy.spin_once(self, timeout_sec=1.0)
        d0 = self.odom
        g0 = gz_pose()
        print('基点 odom=%s gz=%s' % (d0, g0), flush=True)
        t = time.time()
        while time.time()-t < 5.0:
            tw = Twist(); tw.linear.x = 0.3
            self.pub.publish(tw)
            rclpy.spin_once(self, timeout_sec=0.05)
        time.sleep(0.5); rclpy.spin_once(self, timeout_sec=1.0)
        d1 = self.odom
        g1 = gz_pose()
        odom_move = math.hypot(d1[0]-d0[0], d1[1]-d0[1]) if d0 and d1 else None
        gz_move   = math.hypot(g1[0]-g0[0], g1[1]-g0[1]) if g0 and g1 else None
        print('odom 报称位移=%.3fm  gz 实测位移=%.3fm' % (odom_move, gz_move), flush=True)

rclpy.init(); t=T()
try: t.run()
finally: t.destroy_node()