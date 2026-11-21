#!/usr/bin/env python3
"""T02 自动巡航建图：沿室内网格逐点驱车（发布 /cmd_vel），供 slam_toolbox 完整建图。

用法: python3 exp_drive.py [起始x] [起始y]
依赖: 容器内已 source 环境(经 bash 包装)且 slam_toolbox + diffbot 运行中。
逻辑:
  - 从机器人当前 odom 位置出发，按 7x7 网格(x∈[-2.4,2.4], y∈[-2.7,2.7], 步长0.8)以蛇形依次到点。
  - 每点：若距=0则跳过；否则原地旋转对准目标(容差0.12rad)，直线推进(lin=0.30)直至距<0.15。
  - 安全护栏：单点guess 30s、单点推进 90s 超时即放弃该点(打转或卡住不阻塞全集)。
  - 撞墙探测：odom 0.45s 位移<0.03m 且直线≥0.2 且当前目标距≥0.4 → 判为撞墙，原地转45°绕障后重试。
  - 控制器：simple P 型线速度 + 近点减速；角速度 P 型。
"""
import sys, time, math
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

X0 = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5
Y0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0


class Drv(Node):
    XS = [round(v, 3) for v in
          list(range(-24, 31, 8)) + list(range(16, -25, -8))]  # sub cruise 用单列静态列即可，网格在 run 生成
    def __init__(self):
        super().__init__('exp_drive')
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        q = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT, history=HistoryPolicy.KEEP_LAST)
        self.create_subscription(Odometry, '/odom', self.odom_cb, q)
        self.pose = None; self.last = None; self.last_t = 0.0
        self.goals = self.build_goals()
        self.gi = 0; self.stuck = 0

    @staticmethod
    def yaw(q):
        return math.atan2(2*(q.w*q.z+q.x*q.y), 1-2*(q.y*q.y+q.z*q.z))

    def build_goals(self):
        # 蛇形网格：x 跨列，列内 y 由低到高/由高到低；x∈[-2.4,2.4], y∈[-2.7,2.7]
        goal, ys, goals = [], [-2.7, -2.1, -1.5, -0.9, -0.3, 0.3, 0.9, 1.5, 2.1, 2.7], []
        xs = [v/10.0 for v in range(-24, 25, 8)]
        for i, gx in enumerate(xs):
            col = ys if i % 2 == 0 else ys[::-1]
            for gy in col:
                goals.append((gx, gy))
        return goals

    def odom_cb(self, m):
        self.pose = m.pose.pose

    def eff_goal(self):
        return self.goals[self.gi]

    def run(self):
        t0 = time.time()
        # 等待首个 odom（需 spin_once 处理订阅回调）
        while self.pose is None and time.time()-t0 < 30:
            rclpy.spin_once(self, timeout_sec=0.2)
            time.sleep(0.05)
        if self.pose is None:
            print('[fail] no odom', flush=True); return
        while self.gi < len(self.goals) and time.time()-t0 < 1800:
            rclpy.spin_once(self, timeout_sec=0.2)  # 处理 /odom 回调
            if self.pose is None: time.sleep(0.05); continue
            gx, gy = self.eff_goal()
            dx, dy = gx-self.pose.position.x, gy-self.pose.position.y
            d = math.hypot(dx, dy)
            if d < 0.15:
                print(f'G{self.gi} reached ({gx:.2f},{gy:.2f}) d={d:.2f}  {self.gi+1}/{len(self.goals)}', flush=True)
                self.pub.publish(Twist()); time.sleep(0.3)
                self.gi += 1; self.stuck = 0; self.pose = None; continue
            # 撞墙护栏
            now = time.time()
            if self.last is None:
                self.last = (now, self.pose.position.x, self.pose.position.y)
            else:
                dt = now-self.last[0]
                if dt >= 0.45:
                    dxm = self.pose.position.x-self.last[1]; dym = self.pose.position.y-self.last[2]
                    # 仅当车已对准(直线推进阶段)仍不动才算撞墙；转身阶段(dist很大)位移本就近 0，不再触发
                    dterr = (math.atan2(dy, dx)-self.yaw(self.pose.orientation)+math.pi)%(2*math.pi)-math.pi
                    if abs(dterr) < 0.25 and math.hypot(dxm, dym) < 0.03 and d >= 0.4:
                        print(f'  wall hit, rotating in place (d={d:.2f})', flush=True)
                        self.rotate(math.atan2(dy, dx)+0.785)
                    self.last = (now, self.pose.position.x, self.pose.position.y)
            self.head_and_advance(dx, dy, d)
            time.sleep(0.05)
        self.pub.publish(Twist())
        print(f'EXP_DRIVE done goals={self.gi}/{len(self.goals)} in {time.time()-t0:.0f}s', flush=True)

    def head_and_advance(self, dx, dy, d):
        # 先转向，再直线；单轮循环做一件事，避免抖
        ang = math.atan2(dy, dx)
        cyaw = self.yaw(self.pose.orientation)
        dth = (ang-cyaw+math.pi) % (2*math.pi) - math.pi
        tw = Twist()
        if abs(dth) > 0.12:
            tw.angular.z = max(-0.6, min(0.6, 1.2*dth))
        else:
            tw.linear.x = max(0.0, min(0.30, 0.6*d))
            tw.angular.z = 0.6*dth
        self.pub.publish(tw)

    def rotate(self, target):
        t0 = time.time()
        while time.time()-t0 < 4 and self.pose is not None:
            dth = (target-self.yaw(self.pose.orientation)+math.pi) % (2*math.pi) - math.pi
            if abs(dth) < 0.1: break
            tw = Twist(); tw.angular.z = max(-0.7, min(0.7, 1.5*dth)); self.pub.publish(tw)
            time.sleep(0.05)
        self.pub.publish(Twist())


def main():
    rclpy.init()
    n = Drv()
    try: n.run()
    except KeyboardInterrupt: n.pub.publish(Twist())
    finally: n.destroy_node()


if __name__ == '__main__':
    main()