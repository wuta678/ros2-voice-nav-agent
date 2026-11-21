# AI 开发规则

- ROS2 版本：Humble；Python 版本：3.10。
- 节点使用 `rclpy`，遵循 ROS2 命名规范。
- 每个任务只能修改任务卡 `allowed_paths` 中的路径。
- 禁止执行 `sudo`、`rm -rf`、网络下载或修改系统配置。
- 修改接口前先更新并人工确认 `specs/interfaces.yaml`。
- 每次修改后运行对应的构建、测试和验收命令。

