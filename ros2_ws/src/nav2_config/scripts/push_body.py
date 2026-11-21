#!/usr/bin/env python3
"""隔离实验：用 /apply_body_wrench 直接给 base_link 施加前向外力，
   验证车体平动自由度是否物理可行（若可推动 → 问题在 diff_drive 轮→车身力传导）。"""
import rclpy, subprocess, re, time
from rclpy.node import Node
from gazebo_msgs.srv import ApplyBodyWrench
from geometry_msgs.msg import Wrench
from std_msgs.msg import Header

def gz_pos():
    out = subprocess.run(['gz','model','-w','indoor','-m','diffbot','-i'],
                         capture_output=True, text=True, timeout=4).stdout
    m = re.search(r'pose \{\s*position \{\s*x: ([-\d.e+]+)\s*y: ([-\d.e+]+)', out)
    return (float(m.group(1)), float(m.group(2))) if m else (None, None)

class Push(Node):
    def __init__(self):
        super().__init__('push_body')
        self.srv = self.create_client(ApplyBodyWrench, '/apply_body_wrench')
        while not self.srv.wait_for_service(timeout_sec=5.0):
            self.get_logger().warn('waiting /apply_body_wrench...')
    def run(self):
        p0 = gz_pos(); print('before', p0)
        req = ApplyBodyWrench.Request()
        req.body_name = 'diffbot::base_link'
        req.reference_frame = 'world'
        req.reference_point.x = 0.0; req.reference_point.y = 0.0; req.reference_point.z = 0.0
        req.wrench.force.x = 25.0; req.wrench.force.y = 0.0; req.wrench.force.z = 0.0
        req.wrench.torque.x = 0.0; req.wrench.torque.y = 0.0; req.wrench.torque.z = 0.0
        req.duration = rclpy.duration.Duration(seconds=2.0).to_msg() if hasattr(rclpy.duration,'Duration') else None
        if req.duration is None:
            from builtin_interfaces.msg import Duration
            req.duration = Duration(sec=2)
        fut = self.srv.call_async(req)
        rclpy.spin_until_future_complete(self, fut, timeout_sec=5.0)
        print('service responded success=%s' % (fut.result().success if fut.done() else 'N/A'))
        time.sleep(3.0)
        p1 = gz_pos(); print('after', p1)
        if p0 and p1:
            import math
            print('disp=%.3f m (dx=%+.3f dy=%+.3f)' % (math.hypot(p1[0]-p0[0],p1[1]-p0[1]), p1[0]-p0[0], p1[1]-p0[1]))

rclpy.init(); t = Push()
try: t.run()
finally: t.destroy_node()