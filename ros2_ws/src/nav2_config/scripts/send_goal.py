#!/usr/bin/env python3
"""T02 导航验收：向 Nav2 发送一个 /navigate_to_pose 目标点。
用法：python3 /ros2_ws/src/nav2_config/scripts/send_goal.py <x> <y> [yaw] [机器人命名空间]
例：python3 /ros2_ws/src/nav2_config/scripts/send_goal.py 1.0 0.5 0.0
"""
import sys

import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.duration import Duration
from rclpy.node import Node

from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

X = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
Y = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
YAW = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0


def main():
    rclpy.init()
    navigator = BasicNavigator()
    # 本项目定位用 slam_toolbox，不用 amcl；Nav2 生命周期 autostart 已激活。
    # 不调用 waitUntilNav2Active/ waitUntilActionServerAvailable（Humble BasicNavigator 无此方法），
    # goToPose 内部的 action client 会自行等待 navigate_to_pose 服务就绪。
    goal = PoseStamped()
    goal.header.frame_id = "map"
    goal.header.stamp = navigator.get_clock().now().to_msg()
    goal.pose.position.x = X
    goal.pose.position.y = Y
    goal.pose.position.z = 0.0
    goal.pose.orientation.z = __import__("math").sin(YAW / 2.0)
    goal.pose.orientation.w = __import__("math").cos(YAW / 2.0)
    navigator.goToPose(goal)
    while not navigator.isTaskComplete():
        fd = navigator.getFeedback()
        if fd:
            print("进度: %.1f m, 用时 %.1f s" % (fd.distance_remaining,
                                                  fd.navigation_time.nanosec / 1e9),
                  flush=True)
    rclpy.shutdown()
    result = navigator.getResult()
    print("Nav2 结果:", result.name.lower())
    return 0 if result == TaskResult.SUCCEEDED else 1


if __name__ == "__main__":
    sys.exit(main())