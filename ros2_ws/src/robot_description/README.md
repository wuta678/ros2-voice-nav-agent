# robot_description

差速小车 URDF/Xacro 描述（T01：搭建 Gazebo 差速小车）。

- `urdf/diffbot.urdf.xacro`：2 驱动轮 + 2 万向轮 + 顶部激光雷达，含质量/惯性、Gazebo 差速驱动与激光雷达插件。
- 数据流：`/cmd_vel` -> 差速插件 -> 车轮；激光雷达发布 `/scan`；里程计发布 `/odom`。

构建：
```bash
colcon build --packages-select robot_description
```