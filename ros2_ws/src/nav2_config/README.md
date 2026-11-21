# nav2_config

Nav2 参数、室内世界与建图/导航启动配置（迭代 T02：Nav2 与地图）。

## 目录

- `worlds/indoor.world` —— 带墙/门洞/立柱的简易室内世界（供 SLAM 与 Nav2 产生特征）。
- `params/slam_toolbox.yaml` —— slam_toolbox 在线建图/定位参数（frame：map/odom/base_footprint，话题 `/scan`）。
- `params/nav2.yaml` —— Nav2 导航栈参数（controller/planner/bt/costmap 等，`robot_base_frame: base_footprint`）。
- `launch/gazebo_sim.launch.py` —— 共享仿真启动（gzserver indoor world + diffbot + TF），供下面两个复用。
- `launch/mapping.launch.py` —— 建图：室内世界 + diffbot + slam_toolbox，在线发布 `/map`。
- `launch/navigation.launch.py` —— 导航：建图基础上叠加 Nav2 全套导航栈。
- `scripts/save_map.sh` —— 调 `/slam_toolbox/save_map` 保存地图。

## 构建

```bash
scripts/build.sh nav2_config    # 或 colcon build --merge-install --packages-select nav2_config
```

## 建图

```bash
ros2 launch nav2_config mapping.launch.py gui:=false
# 另开终端：手动遥控小车逛一圈
ros2 run teleop_twist_keyboard teleop_twist_keyboard
# 建图满意后保存（容器内）：
scripts/save_map.sh
```

同步交付物到 `sim/maps/`（宿主侧）：

```bash
cp ros2_ws/maps/indoor.yaml ros2_ws/maps/indoor.pgm sim/maps/
```

## 导航

```bash
ros2 launch nav2_config navigation.launch.py gui:=false
# 另开终端：用 rviz2 2D Nav Goal 或 CLI 发送目标点
ros2 run rviz2 rviz2
```

## 发送导航目标（命令行示例）

```bash
ros2 run nav2_simple_commander example_nav_to_pose.py
```