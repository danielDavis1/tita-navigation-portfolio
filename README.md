# TITA 轮足机器人室内导航｜BotBrain 实机集成

在 **Jetson Orin NX** 上集成 TITA 底盘、MID360 和 D435i，连接 **FAST-LIO → RTAB-Map → Nav2**，形成建图、定位与点到点导航链路。本仓库用现场素材、代码差异和历史日志展示项目，不包含完整部署环境。

**个人职责：独立完成实机集成、调试与整合。** 工作重点是将现有开源模块适配到实际机器人，打通传感器、定位、导航和操作界面。

![自主导航演示：地图、目标与导航状态](docs/media/demo.gif)

*点击地图目标后的自主导航录屏：原视频 04:40–05:12 的连续片段，正常速度。已裁去网络信息和相机画面；展示地图、目标和导航状态，不作为定位精度测量。*

| 实机与传感器 | BotBrain 驾驶舱 |
|---|---|
| <img src="docs/media/robot.jpg" width="260" alt="TITA与传感器安装，设备标签已遮盖"> | <img src="docs/media/cockpit.jpg" width="650" alt="驾驶舱与地图，网络信息已裁去，相机画面已遮盖"> |

## 我的工作

| 方向 | 集成与调试内容 |
|---|---|
| 实机接口 | 调整 TITA 传感器话题、图像/点云 QoS，以及关键节点的生命周期启动 |
| 定位链路 | 接入 MID360 + FAST-LIO，将 `/lidar_odom` 接入 RTAB-Map，并调整导航与相机坐标系 |
| 目标执行 | 补充 `/goal_pose` 到 `NavigateToPose` action 的桥接、结果与取消处理 |
| 部署与显示 | 调整 Docker/DDS 配置、网卡选择、图像传输和地图位姿显示 |

BotBrain 已有 TITA 接口框架、网页驾驶舱、Nav2 集成和速度仲裁。个人贡献主要体现在实机适配、模块整合与联调；复用模块和代码差异的来源见[实现与来源](docs/IMPLEMENTATION.md)。

## 架构

```mermaid
flowchart LR
    L["MID360 + 内置 IMU"] --> F["FAST-LIO"]
    F -->|"里程计"| R["RTAB-Map"]
    C["D435i"] -->|"RGB-D"| R
    C -->|"深度转 LaserScan"| N["Nav2"]
    R -->|"地图与定位修正"| N
    F -->|"TF"| N
    T["TITA"] -->|"底盘速度反馈"| N
    W["网页目标"] --> B["目标桥接"] --> N
    N --> M["twist_mux"] -->|"底盘写接口"| T
    J["手柄 / 网页摇杆"] --> M
```

**技术栈：** ROS 2 Humble · Ubuntu 22.04 · Docker Compose · CycloneDDS · FAST-LIO · RTAB-Map · Nav2（SmacPlanner2D + MPPI）· Python / C++ · TypeScript / React。

## 结果与边界

- 2026-04 的历史日志保留多条 Nav2 `Goal succeeded` / `Reached the goal!`：[日志摘录](docs/evidence/navigation-success.txt)。
- 曾试验 Xsens IMU + EKF；保存的主导航配置已切换到 FAST-LIO。切换的最终原因及精度差异未有完整对照记录。
- 没有完整试验总数、外部位置真值或误差统计，不声明成功率、厘米级精度或性能提升。
- 前向深度感知存在侧后方盲区；保存的 launch 未启用 `collision_monitor` 和 `waypoint_follower`。记录反映原型联调，不代表当前版本已重新通过实车验收。

[实现与来源](docs/IMPLEMENTATION.md) · [建图界面与素材处理](docs/MEDIA.md) · [代码差异说明](docs/evidence/README.md)

## 开源基础

基于 [BotBrain / BotBot Robotics](https://github.com/botbotrobotics/BotBrain)，对照提交 [`8507f92`](https://github.com/botbotrobotics/BotBrain/tree/8507f921ba0cc8b898696604308d9240b1339c0f)。复用 [FAST_LIO_ROS2](https://github.com/Ericsii/FAST_LIO_ROS2)、[RTAB-Map](https://github.com/introlab/rtabmap_ros) 和 [Nav2](https://github.com/ros-navigation/navigation2)，不主张其核心算法原创。代码差异保留 BotBrain 的 [MIT 许可证](LICENSE)；照片与录屏不自动按该代码许可证授权。
