#!/usr/bin/env python3
"""简化解析 gz -i 输出，发 0.3 直行量化轮转角 vs 位移。"""
import subprocess, time, re, math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

MID = 0.16/2  # 轮半径

def raw():
    return subprocess.run(['gz','model','-w','indoor','-m','diffbot','-i'],
                          capture_output=True, text=True, timeout=4).stdout

def parse(out):
    m = re.search(r'pose \{\s*position \{\s*x:\s*([-\d.eE+]+)\s*y:\s*([-\d.eE+]+)', out)
    x, y = (float(m.group(1)), float(m.group(2))) if m else (None, None)
    lm = re.search(r'name: "diffbot::left_wheel_joint".*?angle:\s*([-\d.eE+]+)', out, re.S)
    rm = re.search(r'name: "diffbot::right_wheel_joint".*?angle:\s*([-\d.eE+]+)', out, re.S)
    l = float(lm.group(1)) if lm else None
    r = float(rm.group(1)) if rm else None
    return x, y, l, r

class T(Node):
    def __init__(self):
        super().__init__('qdrive')
        self.pub=self.create_publisher(Twist,'/cmd_vel',10)
    def run(self):
        x0,y0,l0,r0=parse(raw())
        print('T0 x=%s y=%s left=%s right=%s'%(x0,y0,l0,r0),flush=True)
        end=time.time()+5.0; tlast=time.time()
        while time.time()<end:
            tw=Twist(); tw.linear.x=0.3; self.pub.publish(tw)
            if time.time()-tlast>=1.0:
                x,y,l,r=parse(raw())
                if l is not None and r is not None and x is not None:
                    dl=l-l0; dr=r-r0
                    exp=(dl+dr)/2*MID
                    act=math.hypot(x-x0,y-y0)
                    print('t=%.1f exp=%+.3fm act=%.3fm dleft=%+.3f dright=%+.3f'%(
                        time.time()-(end-5.0),exp,act,dl,dr),flush=True)
                tlast=time.time()
            rclpy.spin_once(self,timeout_sec=0.05)
        self.pub.publish(Twist())
        x,y,l,r=parse(raw())
        if x is not None:
            print('T5 x=%.3f y=%.3f disp=%.3f'%(x,y,math.hypot(x-x0,y-y0)),flush=True)

rclpy.init(); t=T()
try: t.run()
finally: t.destroy_node()