#!/usr/bin/env python3
"""用 gazebo /get_joint_properties 服务查物理关节速度，分辨根因A子环节。

发 /cmd_vel linear.x=0.3 期间反复查询 left_wheel_joint 的 gazebo 物理真实速度。
- 若≈3.75 rad/s            -> diff_drive 已施力、物理转了轮（位移=0 另有原因）。
- 若≈0                     -> diff_drive 未施力 / gazebo 未驱动轮（物理环节问题）。
"""
import sys, time, math
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import Twist
from gazebo_msgs.srv import GetJointProperties


class GazWheel(Node):
    def __init__(self, dur):
        super().__init__('exp_gazwheel')
        self.deadline = time.time() + dur
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.cli = self.create_client(GetJointProperties, '/gazebo/get_joint_properties')
        self.samples = []
        self.joint = 'left_wheel_joint'
        while not self.cli.wait_for_service(timeout_sec=3.0):
            self.get_logger().warn('wait service')
        self.create_timer(0.3, self.tick)

    def tick(self):
        tw = Twist(); tw.linear.x = 0.3
        self.cmd_pub.publish(tw)
        if time.time() >= self.deadline:
            self.cmd_pub.publish(Twist())
            self.report(); rclpy.shutdown(); return
        req = GetJointProperties.Request(); req.joint_name = self.joint
        fut = self.cli.call_async(req)
        try:
            resp = fut.result(timeout=2.0)
            v = resp.velocity[0] if resp.velocity else math.nan
            e = resp.effort[0] if resp.effort else math.nan
            self.samples.append((time.time(), v, e))
        except Exception as ex:
            self.samples.append((time.time(), math.nan, math.nan))

    def report(self):
        if not self.samples:
            print('RESULT: NO_SAMPLES', flush=True); return
        vals = [s for s in self.samples if not math.isnan(s[1]) and len(s) == 3]
        ve = [(v, e) for _, v, e in self.samples]
        avgv = sum(v for v, _ in ve if not math.isnan(v)) / max(1, sum(1 for v, _ in ve if not math.isnan(v)))
        print(f'RESULT joint={self.joint} samples={len(self.samples)}', flush=True)
        for t, v, e in self.samples[-6:]:
            print(f'RESULT t={t-self.samples[0][0]:5.1f}s velocity={v:.4f} effort={e:.4f}', flush=True)
        print(f'RESULT avg_velocity={avgv:.4f} rad/s (期望 3.75)', flush=True)


def main():
    dur = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0
    rclpy.init()
    node = GazWheel(dur)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()


if __name__ == '__main__':
    main()