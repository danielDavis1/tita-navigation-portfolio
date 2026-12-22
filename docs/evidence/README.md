# 代码与日志来源

- `navigation-bridge.patch`：现场 `nav2_utils.py` 相对BotBrain基线的差异。
- `tita-adapter.patch`：现场TITA读接口与启动文件相对同一基线的差异。
- `navigation-success.txt`：历史导航容器日志中的目标到达记录，保留原时间戳。

基线：[`8507f921ba0cc8b898696604308d9240b1339c0f`](https://github.com/botbotrobotics/BotBrain/tree/8507f921ba0cc8b898696604308d9240b1339c0f)。差异在整理过程中从保存的工作树导出，未加入作者署名推断。

项目负责人确认独立完成实机集成、调试和整合。上述patch用于审阅项目适配内容，不表示其中每行代码均为个人原创，也不是可独立部署的完整代码包。导航日志不提供试验总数、失败次数或位置真值，不用于计算成功率与误差。

代码差异沿用原项目MIT条款，见仓库根目录 `LICENSE`。现场笔记、完整配置、原始媒体与地图数据库不纳入这个展示仓库。
