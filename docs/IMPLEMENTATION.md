# 项目实现与证据边界

对照基础是设备保留的 BotBrain 提交 `8507f921ba0cc8b898696604308d9240b1339c0f`。本项目由本人独立完成实机集成、调试和整合，主要复用现有模块。本页用代码差异说明适配内容，保留上游代码与算法的来源；独立实施项目不等于逐行原创全部代码。

## 上游已有与项目变化

| 模块 | 上游已有 | 保存版本中的变化 | 依据 |
|---|---|---|---|
| TITA接口 | 读写节点、命令消息和命名空间配置 | 修正IMU话题；相机源参数化；图像/点云BEST_EFFORT订阅；启用启动处理器 | [接口差异](evidence/tita-adapter.patch) |
| 网页目标执行 | 网页地图、目标话题、Nav2服务器、取消服务 | 增加目标订阅与action client，处理目标响应/结果和取消话题 | [目标桥接差异](evidence/navigation-bridge.patch) |
| 定位与建图 | RTAB-Map、Nav2和相机集成 | 增加MID360/FAST-LIO工作区与启动服务，RTAB订阅 `/lidar_odom`，调整frame | 现场配置与启动文件；路径见下表 |
| 部署与显示 | Compose、CycloneDDS、相机和地图组件 | 增加网卡校验/路由选择；图像格式兼容；地图位姿回退优先使用 `/localization_pose` | 现场代码与复盘笔记 |

没有公开完整设备备份。以下路径用于在原工程核对实现，并非声称这些文件已全部放进此仓库：

| 核对点 | 原工程路径 |
|---|---|
| LIO启动与容器 | `scripts/start_mid360_lio.sh`、`docker-compose.yaml`、相邻 `mid360_lio_ws/` |
| 建图里程计输入 | `botbrain_ws/src/bot_localization/bot_localization/launch/rtabmap_single_camera.launch.py` |
| 导航frame | `botbrain_ws/src/tita_pkg/config/nav2_params.yaml` |
| DDS网卡选择 | `botbrain_ws/src/tita_pkg/tita_setup.bash` |
| Xsens融合项 | `botbrain_ws/src/bot_localization/bot_localization/config/ekf_xsens.yaml` |
| 地图显示回退 | `frontend/src/hooks/ros/useMapPose.tsx` |

## 几个可解释的工程选择

**位姿与速度反馈。** 保存的主链路使用 FAST-LIO 提供局部位姿、RTAB-Map 提供地图与定位修正，Nav2 控制器仍使用底盘 `/odom` 速度反馈。不能笼统说“完全替换了底盘里程计”。导航主TF为 `map → camera_init → body`，相机外参随之配置。

**Xsens实验。** EKF配置中平移信息来自底盘，Xsens提供航向和Z轴角速度；保留有禁用融合做基线检查的文件。缺少最终故障归因与A/B数据，因此只记录方案演进，不写“Xsens精度不够”或“换激光后精度提升多少”。

**通信排查。** 代码有话题、QoS、网卡与ROS通信环境调整，不能据此认定当年的唯一原因是domain不一致或某块网卡。现阶段未给出完整故障前后记录。

**网页桥接。** 项目新增目标topic到action的转换；不是从零开发Nav2或整套网页导航。异步目标发送、响应和结果处理可在diff中核对。历史成功日志不代表断网、连续目标和取消操作的全部边界已通过测试。

## 不作为个人原创或实测成绩

- `tita_write.py` 的命令写入内容沿用上游；主要变化是执行权限。
- SmacPlanner2D、MPPI和主要速度阈值已存在于上游配置，未提供独立算法改进或调参收益证据。
- `twist_mux` 和优先级框架、网页地图、生命周期框架均有上游基础。
- Nav2到点阈值不是外部测得的平均误差；日志中的成功条数也不是成功率。
- 素材中显示的是不同时间点的界面，不能单凭某张截图判定当时运行的是哪套里程计。

## 当前材料能证明什么

历史日志支持“软件曾报告到达目标”；现场代码支持上面的架构与项目改动；媒体展示真实设备和界面。录屏来自点击地图目标后的自主导航，项目负责人已确认其控制方式及素材可公开使用。个人职责为独立集成与联调，不将diff中的全部代码标为逐行原创。定位误差、成功率和方案切换的最终原因仍缺少完整测试记录，不作推定。
