# 测试报告 · Zircon / M01 / EI 小地图 V/T 修复复测 r05

- 执行日期和时区：2026-12-20 JST
- 源码提交：`f74cd9257480d3b8b03a69dd769aee544cc46766`
- 源码分支：`qa/m01-resume-20261220`
- 测试模式：普通 QaAlpha、PC 默认 EI 复古 UI、Godot 4.6.3 Mono、独立 loopback ServerCore、复制 System.db 和 disposable Users.db
- 本次范围：M01 / T-04 的 EI 小地图显示、尺寸切换和移动恢复；补充 T-01 临时角色删除后新进程重登复核

## 结果

| 操作 | 结果 | 状态 |
|---|---|---|
| `V` | 右上角小地图在真实 EI 画面中隐藏，再次按 `V` 恢复；地图地形、玩家点和地图标记可见。 | PASS（窄范围） |
| `T` 修复前 | EI `T` 分支被通用交易键位提前返回；分支顺序调整后，布局刷新又把尺寸重置为 `128×128`。 | BUG-025 复现 |
| `T` 修复后 | 小地图真实从 `128×128` 放大到 `256×256`，仍贴右上角；再次按 `T` 还原为 `128×128`。 | PASS（窄范围） |
| 关闭尺寸后按 `Up` | 客户端收到 `UserLocation`，世界画面和正常移动保持可用。 | PASS（相邻反例） |

## 修复

`GameScene` 现在在通用 `TradeRequest` 分发前处理 EI 裸 `T`。`MiniMapDialog.ApplyLegacyEiLayout()` 保留当前 `IsLarge` 状态并同步 `Size`、`Area`、`Panel`；`LayoutHud()` 按当前 surface 宽度右对齐。客户端构建通过，0 error。

修复前的第一处分歧由真实 EI 日志和源码共同确认：`T` 输入先命中通用交易绑定；将分支提前后，`LayoutHud()` 又强制把有效的 256 surface 改回 128。修复后同一 `V→V→T→T→Up` 原 UI 路径通过，BUG-025 标为 `FIXED_VERIFIED`。

地图首帧资源诊断为 `missingLibraries=0`、`missingTextures=0`、`emptyImageEntries=0`。本次没有产生交易请求、地图切换或资源缺失。

## T-01 临时角色删除后重登复核

普通 QaAlpha 通过 PC 默认 EI UI 创建临时角色并真实进入世界，随后使用 Alt+X 和 EI 确认返回选角界面。选中临时角色后等待 EI 删除确认倒计时，确认删除；服务端创建和删除记录、客户端删除回包与选角列表数量变化相互对应。停止删除后的客户端，以同一 disposable Users.db 和全新 GodotClient 进程重新登录到选角界面，客户端记录角色数由 2 回到 1，最终截图只显示原角色。

该补测闭环了删除后重新登录确认角色不再出现，记 T-01 窄 PASS。公开报告不包含账号、密码、原始日志、数据库或未审查截图。源码台账提交为 `2ae277d4c834e2579b4cf65581fd0fb8cbeb6769`。

## 隔离与证据边界

测试服务只监听 loopback，服务端 CWD、打开的运行文件、数据库哈希和端口清理证明均保存在执行机的 M01 证据目录。System.db 前后哈希一致；Users.db 是一次性副本。公开报告不包含账号、密码、密钥、原始截图、原始日志或数据库。

M01 仍为 `IN_PROGRESS`。本次将 T-04 子项推进为窄范围 PASS，并修复 BUG-025；随后对未复测的 `0→D001` 门点执行独立 BFS 和普通 EI 方向键路线，前 180 步持续收到 `UserLocation` 后停在市场建筑/树木边缘，没有第二次 `MapChanged`，T-03 继续 `BLOCKED`，不判传送 BUG。当前台账计数为：`PASS 30 / EXPECTED_REJECT 2 / KNOWN_LIMIT 1 / BUG 0 / BLOCKED 4`。没有进入 M02。
