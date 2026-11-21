# 具身 Agent：语音交互 + RAG 知识库 + 移动底盘（PC 仿真）

普通 PC（Windows + Docker 内运行 Ubuntu 22.04 / ROS2 Humble）上，用 Gazebo 仿真跑通
**语音提问 → ASR → RAG → LLM → TTS → Nav2 导航** 的完整闭环，不购买额外硬件。

## 能力

- 语音/文字指令意图识别（Ollama qwen2.5:3b Function Calling）
- 设备知识问答（ChromaDB + Ollama embeddings RAG，`/rag_query`）
- 语音指令导航（`llm_agent` → `nav_bridge` 常驻 `BasicNavigator` → Nav2 → Gazebo）
- TTS 播报 + 回声门控（宿主 `voice_host.py`，播放后 0.4s 迟滞）
- 语音异常提示（未听清 / 检索空 / 导航失败）

## 架构与文档

- 架构图/架构说明：[docs/architecture.md](docs/architecture.md)
- 敏捷开发计划：[docs/项目技术文档/03.PC端敏捷开发计划.md](docs/项目技术文档/03.PC端敏捷开发计划.md)
- 测试用例与验收标准（含实测验收记录）：[docs/项目技术文档/05.测试用例与验收标准.md](docs/项目技术文档/05.测试用例与验收标准.md)
- 运行指引 / 操作顺序：[docs/项目文档/06_开发环境运行指引.md](docs/项目文档/06_开发环境运行指引.md)、[08_操作执行顺序.md](docs/项目文档/08_操作执行顺序.md)
- 演示与录屏脚本：[docs/demo.md](docs/demo.md)

## 快速验收

导航可达性验收（6 目标点包括三号会议室 `1.0,-1.4`）：

```bash
bash /ros2_ws/src/nav2_config/scripts/acceptance_suite.sh   # 期望 SUCCESS 6/6
```

关键 ROS2 包：`llm_agent`、`rag_node`、`nav_bridge`、`nav2_config`。
入口点注意：`ros2 run llm_agent agent`（非 `llm_agent`）。

## 已知限制

端到端延迟（语音→小车开始移动）实测 ≈5.4s，受 **CPU-only 推理上限（~7 tok/s）** 限制，
验收阈值已据此放宽至 ≤7s（详见验收标准文档）。

> 环境 Op：Docker 容器代号 `embodied_sim`，宿主侧语音脚本见 `scripts/host_voice/voice_host.py`。