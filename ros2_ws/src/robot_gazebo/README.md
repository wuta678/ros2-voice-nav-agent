# robot_gazebo

Gazebo 仿真资产与生成本（T01：搭建 Gazebo 差速小车）。

- `worlds/empty.world`：空世界（地面 + 太阳）。
- `launch/spawn.launch.py`：启动 gzserver/gzclient、robot_state_publisher、joint_state_publisher 并把 `diffbot` 生成到仿真中。

启动：
```bash
colcon build --packages-select robot_gazebo
ros2 launch robot_gazebo spawn.launch.py
```

验证：`ros2 topic list` 应看到 `/scan`、`/odom`、`/cmd_vel`、`/tf`。