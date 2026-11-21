#!/usr/bin/env python3
"""发 3s 角速度，期间每 0.3s 读一次 gazebo 模型关节 angle，验证物理是否真的在转。"""
import subprocess
import time
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class T2(Node):
    def __init__(self):
        super().__init__('cmd_and_poll')
        self.pub=self.create_publisher(Twist,'/cmd_vel',10)
    def angle(self):
        try:
            out=subprocess.run(['gz','model','-w','indoor','-m','diffbot','-i'],
                               capture_output=True,text=True,timeout=3).stdout
            for ln in out.splitlines():
                if 'left_wheel_joint' in ln:
                    pass
                if ln.strip().startswith('angle:'):
                    pass
            # 直接取 left_wheel_joint 段下面的 angle
            return out
        except Exception as e:
            return 'ERR '+str(e)
    def run(self):
        t0=time.time()
        print('ANG0', self.angle().count('angle:') , flush=True)
        end=time.time()+3.0
        n=0
        while time.time()<end:
            tw=Twist(); tw.angular.z=1.0; self.pub.publish(tw)
            self.pub.publish(tw); n+=1
            if n%3==0:
                print('POLL', self.angle(), flush=True)
            rclpy.spin_once(self,timeout_sec=0.05)
        self.pub.publish(Twist())
        print('FINAL', self.angle(), flush=True)

rclpy.init(); t=T2()
try: t.run()
finally: t.destroy_node()