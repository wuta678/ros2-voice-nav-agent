#!/usr/bin/env python3
"""轮速探针：发 /cmd_vel linear.x=0.3 期间采样 /joint_states 的轮转速。

期望：lin=0.3, radius=0.08 -> left/right wheel = 0.3/0.08 = 3.75 rad/s。
若轮速≈3.75  -> diff_drive 已发命令且 gazebo 转动了轮；
若轮速≈0     -> diff_drive 没施力 或 gazebo 物理不驱动轮（torque/contact）。
"""
import sys, time, math
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import Twist
from sensor_msgs.msg import JointState


class WheelProbe(Node):
    def __init__(self, dur):
        super().__init__('exp_wheel')
        self.deadline = time.time() + dur
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        qos = QoSProfile(depth=50, reliability=ReliabilityPolicy.BEST_EFFORT,
                         history=HistoryPolicy.KEEP_LAST)
        self.create_subscription(JointState, '/joint_states', self.js_cb, qos)
        self.vels = []
        self.latest = {}

    def js_cb(self, msg):
        if time.time() < self.deadline + 0.5:
            d = {n: v for n, v, _ in zip(msg.name, msg.velocity, msg.position)}
            self.latest = d
            self.vels.append((time.time(), d.get('left_wheel_joint'),
                              d.get('right_wheel_joint')))

    def tick(self):
        tw = Twist(); tw.linear.x = 0.3
        self.cmd_pub.publish(tw)
        if time.time() >= self.deadline:
            self.cmd_pub.publish(Twist())
            self.report()
            rclpy.shutdown()

    def report(self):
        if not self.vels:
            print('RESULT: NO_JS', flush=True); return
        ls = [v[1] for v in self.vels if v[1] is not None]
        rs = [v[2] for v in self.vels if v[2] is not None]
        avg = lambda a: sum(a)/len(a) if a else math.nan
        print(f'RESULT js_samples={len(self.vels)}', flush=True)
        print(f'RESULT left_wheel rad/s: first={ls[0]:.3f} last={ls[-1]:.3f} avg={avg(ls):.3f}  (期望 3.75)' if ls else 'RESULT left: none', flush=True)
        print(f'RESULT right_wheel rad/s: first={rs[0]:.3f} last={rs[-1]:.3f} avg={avg(rs):.3f}  (期望 3.75)' if rs else 'RESULT right: none', flush=True)
        print(f'RESULT joints={sorted(self.latest.keys())}' if self.latest else 'RESULT latest none', flush=True)


def main():
    dur = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0
    rclpy.init()
    node = WheelProbe(dur)
    node.create_timer(0.1, node.tick)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()


if __name__ == '__main__':
    main()