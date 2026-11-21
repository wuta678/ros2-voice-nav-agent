# Demo 流程

1. 启动仿真与总启动文件。
2. 通过 `/voice_text` 发布中文指令，验证文字链路。
3. 检查 `/llm_response`，再接入 ASR 与 TTS。
4. 使用 `scripts/run_acceptance.sh` 执行自动验收。


## 演示视频录制脚本（桌面录屏，如 OBS）

> 录屏需在宿主机桌面进行；Gazebo 画面见于容器/RViz。录制前先确认 `bringup` 与各节点
> （`nav_bridge`、`llm_agent agent`、`voice_host`）已正常运行（`ros2 node list` 校验）。

**段落 1：文字导航闭环**（不依赖麦克风，录屏稳定）
1. 终端发布 `ros2 topic pub --once /voice_text std_msgs/msg/String "data: 去三号会议室"`
2. 说明：Ollama 判定 navigate_to → nav_bridge → Nav2 规划 → 小车移动 → `/llm_response` 语音“已到达三号会议室”。

**段落 2：知识问答闭环**
1. 发布 `ros2 topic pub --once /voice_text std_msgs/msg/String "data: 设备报警怎么处理"`
2. 说明：意图 query_knowledge → rag_node 检索 ChromaDB → 语音回答，机器人不导航。

**段落 3：真实语音（可选，需麦克风）**
1. 直接对麦克风说“去一号点位”，演示 ASR → 意图 → 导航 → TTS 播报。

**段落 4：异常处理**
1. 发布空 `/voice_text`（`data: `）→ 应播报“抱歉，我没听清，请再说一遍。”；
2. 未知地点：文字链路“去火星”可能被 LLM 偶发路由成兜底问答而非导航意图，导致不触发
   “不知道地点”。为录屏稳定，建议直接注入导航意图以命中 `nav_bridge` 异常分支（已验证稳定输出且不崩溃）：

   ```bash
   ros2 topic pub --once /navigate_to voice_rag_interfaces/msg/NavigateTo "{location_name: '火星'}"
   ```

   → 应播报“抱歉，不知道地点「火星」，请在已有的会议室/点位/大厅中选择。”；
   若仍需文字链路演示，可改为“去不存在的点位”等词，多次重试直到 LLM 判为导航。
3. 依次说明各异常均有语音提示、系统不崩溃。

**结束**：切回 RViz 展示最终到达姿态，出画。
> 录制后用 `ffmpeg -i demo.mp4 -vf fps=30 demo_1080p.mp4` 归一化分辨率/码率再交付。

