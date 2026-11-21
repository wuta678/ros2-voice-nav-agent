#!/usr/bin/env python3
import rclpy, time, threading
from rclpy.node import Node
from std_msgs.msg import String

CASES = [("P1 文字导航","去三号会议室",40),("P2 知识问答","设备报警怎么处理",20),("P3 导航","去一号点位",40),("P4a 未听清","",4),("P4b 未知地点","去火星",8)]

class D(Node):
    def __init__(self):
        super().__init__("demo_final"); self.t0=time.time()
        self.pub=self.create_publisher(String,"/voice_text",10)
        self.create_subscription(String,"/llm_response",self.cb,10)
    def cb(self,m): 
        print(f"[{time.time()-self.t0:6.2f}s] {m.data}",flush=True)

def main():
    rclpy.init(); d=D()
    def run():
        for tag,cmd,wait in CASES:
            print(f"=== {tag}: {cmd!r} ===",flush=True)
            d.pub.publish(String(data=cmd)); time.sleep(wait)
        print("===== DONE =====",flush=True); rclpy.shutdown()
    threading.Thread(target=run,daemon=True).start(); rclpy.spin(d)
main()