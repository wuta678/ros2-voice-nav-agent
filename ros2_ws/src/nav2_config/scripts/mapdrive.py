#!/usr/bin/env python3
"""mapdrive: 基于 gz 世界位姿(不依赖 odom)的简单 waypoint 建图驱动。
  避开 exp_drive 的 odom-朝向 失步问题，直接读 gz model 世界位姿做反馈。
  覆盖工作区右半(含验收点 1.0,-1.4)与 spawn 区域，供 slam_toolbox 建图。"""
import subprocess, re, time, math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

def gz_pose():
    out = subprocess.run(['gz','model','-w','indoor','-m','diffbot','-i'],
                         capture_output=True, text=True, timeout=5).stdout
    # 模型顶层 pose { position{ x y z } orientation{ x y z w } }
    m = re.search(
        r'pose \{\s*position \{\s*x: ([-\d.eE+]+)\s*y: ([-\d.eE+]+)\s*z: ([-\d.eE+]+)'
        r'\s*\}\s*orientation \{\s*x: [-\d.eE+]+\s*y: [-\d.eE+]+\s*z: ([-\d.eE+]+)\s*w: ([-\d.eE+]+)',
        out)
    return m

def gz_xy_yaw():
    m = gz_pose()
    if not m:
        return None, None
    x, y, zq, wq = float(m.group(1)), float(m.group(2)), float(m.group(4)), float(m.group(5))
    yaw = math.atan2(2*(wq*zq), 1-2*(zq*zq))
    return (x, y), yaw

GOALS = [
    (1.50, 0.00),
    (1.50, -1.55),
    (0.45, -1.55),
    (1.05, -0.85),
    (0.45, -0.10),
    (1.05, -0.10),
    (1.05, -1.40),   # 验收点附近
]

class MapDrv(Node):
    def __init__(self):
        super().__init__('mapdrive')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
    def yaw_diff(self, target, cur):
        return (target-cur+math.pi) % (2*math.pi) - math.pi
    def turn_to(self, target_yaw, timeout=15, tol=0.08):
        t0 = time.time()
        while time.time()-t0 < timeout:
            pos, yaw = gz_xy_yaw()
            if pos is None:
                time.sleep(0.05); continue
            d = self.yaw_diff(target_yaw, yaw)
            if abs(d) <= tol:
                break
            tw = Twist(); tw.angular.z = max(-0.5, min(0.5, d)); self.pub.publish(tw)
            time.sleep(0.05)
        self.pub.publish(Twist())
    def go_to(self, gx, gy, timeout=60, tol=0.15):
        t0 = time.time()
        while time.time()-t0 < timeout:
            pos, yaw = gz_xy_yaw()
            if pos is None:
                time.sleep(0.05); continue
            dx, dy = gx-pos[0], gy-pos[1]
            d = math.hypot(dx, dy)
            if d <= tol:
                return True
            tyaw = math.atan2(dy, dx)
            dd = self.yaw_diff(tyaw, yaw)
            tw = Twist()
            if abs(dd) > 0.15:
                tw.angular.z = max(-0.5, min(0.5, dd))
            else:
                tw.linear.x = min(0.28, d)
                tw.angular.z = 0.5*dd
            self.pub.publish(tw)
            time.sleep(0.05)
        self.pub.publish(Twist())
        return False
    def run(self):
        # 先确保 gz 可达
        pos, _ = gz_xy_yaw()
        if pos is None:
            print('[fail] gz model unreachable', flush=True); return
        for i, (gx, gy) in enumerate(GOALS):
            ok = self.go_to(gx, gy)
            print(f'G{i} to ({gx:.2f},{gy:.2f}) -> {"reached" if ok else "TIMEOUT"}', flush=True)
            if ok:
                time.sleep(0.5)
        self.pub.publish(Twist())
        print('MAPDRIVE done', flush=True)

rclpy.init(); n = MapDrv()
try: n.run()
finally: n.destroy_node()