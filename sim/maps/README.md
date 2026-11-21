# maps

T02 / Nav2 与地图 —— 交付地图目录。

## 说明

`sim/` 未挂载进 Docker 容器，因此 slam_toolbox 产出的地图先保存在容器可写的
`ros2_ws/maps/`（持久化到宿主 `ros2_ws/maps/`），再同步复制到本目录作为交付物。

## 产出流程

1. 容器内建图：
   ```bash
   ros2 launch nav2_config mapping.launch.py gui:=false
   # 遥控小车逛一圈后：
   scripts/save_map.sh
   ```
   → 生成 `ros2_ws/maps/indoor.{yaml,pgm}`。

2. 宿主侧同步到本目录：
   ```bash
   cp ros2_ws/maps/indoor.yaml ros2_ws/maps/indoor.pgm sim/maps/
   ```

## 当前地图

（由 `mapping.launch.py` 生成的 `indoor` 地图存放于此。）