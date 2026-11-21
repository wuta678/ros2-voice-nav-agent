# 架构说明

技术文档 -> `specs/` 规格 -> AI 任务编排 -> ROS2 包代码 -> Gazebo/Nav2 仿真 -> 自动验收 -> 人工评审。

接口契约以 `specs/interfaces.yaml` 为唯一事实源，任务边界以 `specs/tasks.yaml` 为准。


## 系统架构图（PC 仿真）

```
                 ┌──────────────────────────────────────────────────────────────┐
 麦克风 ──VAD──► │  宿主 voice_host.py                                            │
                 │  ASR(SenseVoice) ──┤ /voice_text ├──► ┌─┬─► TTS(Edge-TTS)     │
                 │  回声门控(_gate+GATE_HOLD)          │  播报 ──► 音箱            │
                 └────────────────────────────────────│──────────────────────────┘
                                                      ▼
                                        ┌────────────────────────────┐
 意图分发 ─ llm_agent ──► /llm_response  │   ROS2 中间（CPU 容器）      │
   /voice_text ──► Ollama(qwen2.5:3b)   │──► /navigate_to (NavigateTo) │
                                        └───────┬────────────────────┘
                                query_knowledge │
                                  ┌─────────────▼─────────────────┐
                                  │ rag_node ── ChromaDB + Ollama  │
                                  └───────────────────────────────┘
                                        /navigate_to
                                            │
                              ┌─────────────┴─────────────┐
                              │ nav_bridge（常驻BasicNavigator）│
                              │ 解析坐标→NavigateToPose action │
                              └─────────────┬─────────────┘
                                            ▼
                             Nav2（planner/controller + 生命周期器）
                                            │ /cmd_vel
                                            ▼
                              Gazebo 仿真底盘（diff_drive + LiDAR）
                                            │ /odom /scan → map/localization
                                            ▼
                                   保存地图 indoor.pgm（SLAM Toolbox）
```

**关键节点**：
- `llm_agent`：订阅 `/voice_text`，Ollama Function Calling 区分 `query_knowledge` / `navigate_to` / 自由回答，输出 `/llm_response`（含错误语音提示与未听清提示）。
- `rag_node`：`/rag_query` 服务，检索 ChromaDB，回答设备维护等知识问题。
- `nav_bridge`：订阅 `/navigate_to`，持**常驻** `BasicNavigator` 调 Nav2 action，反馈到达/失败。
- `voice_host`：宿主侧，负责 ASR、TTS、回声门控（播放时置位 `_gate`，含 0.4s 播放后迟滞）。
- Gazebo + Nav2：差速底盘仿真、SLAM Toolbox 建图、Nav2 导航。

