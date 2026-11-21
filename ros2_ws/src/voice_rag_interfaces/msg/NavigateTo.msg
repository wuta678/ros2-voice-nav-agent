# 导航意图消息：LLM 只输出归一化地点名，坐标由 nav_bridge 查表填充。
string location_name   # 归一化地点名，如 “三号会议室”
float64 x
float64 y
float64 yaw
string description     # 可读说明 / 错误提示