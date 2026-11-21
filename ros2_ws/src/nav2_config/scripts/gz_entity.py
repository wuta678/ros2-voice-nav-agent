#!/usr/bin/env python3
"""查 diffbot 模型的 world 位姿与线/角速度，确认是否陷地/卡死/在动。
用 gazebo_msgs/GetEntityState"""
import time
import rclpy
from rclpy.node import Node
from gazebo_msgs.srv import GetEntityState

class G(Node):
    def __init__(self):
        super().__init__('gz_entity')
        self.cli=self.create_client(GetEntityState,'/get_entity_state')
        self.t=self.create_timer(1.0,self.tick)
        self.n=0
    def tick(self):
        if self.n>=4: 
            raise SystemExit
        if self.cli.service_is_ready():
            req=GetEntityState.Request(); req.name='diffbot'; req.reference_frame='world'
            fut=self.cli.call_async(req)
            rclpy.spin_until_future_complete(self,fut,timeout_sec=5)
            if fut.done():
                s=fut.result().state
                p=s.pose.position; o=s.pose.orientation
                v=s.twist.linear; w=s.twist.angular
                print('STATE pos=(%.3f,%.3f,%.3f) ori_q=%.3f lin=(%.3f,%.3f,%.3f) ang=(%.3f,%.3f,%.3f)'%(
                    p.x,p.y,p.z,o.z,v.x,v.y,v.z,w.x,w.y,w.z), flush=True)
                self.n+=1
            else:
                print('get_entity_state TIMEOUT', flush=True)
        else:
            print('not ready', flush=True)

rclpy.init(); n=G()
try:
    while True: rclpy.spin_once(n,timeout_sec=0.5)
except SystemExit:
    n.destroy_node()