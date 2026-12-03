# 测试计划 · Zircon / PC 物品提示 / 动态状态文案 r01

- 目标与范围：清理 `GameScene` 物品提示中剩余的固定英文状态：复活就绪/倒计时、Fragment 名称、Gem Purity 等级词、性别与 Max/Unknown 需求、空插槽、修理/出售/存放/交易/丢弃限制、绑定/不可精炼的书页状态及套装标题。中文模式提供中文文案；英语继续返回原文。`StatDescription` 自动生成的属性名和数据库 `ItemInfo.Description` 不属于本轮。
- 对应源码或分支：`fix/npc-dialog-layout-20261202`；使用可由生产 `GameScene` tooltip builder 与既有 `UIItemTooltipLocaleAudit` 共用的本地化格式器，测试后记录客户端 SHA。
- 测试环境、客户端数量、角色与数据准备：本地 Linux 工作站；一个 Godot 4.6.3 .NET `UITestScene --ui-audit --lang CHINESE` 进程，Xvfb 1280×960、Godot viewport 800×600，全新临时 XDG 配置。`MIR3_EI_ROOT` 指向临时只读 `Data/System.db` 副本；审计用构造的 `ClientUserItem` 和纯内存状态，不启动 ServerCore、不登录、不写用户数据库。
- 执行顺序、分工及前置条件：先提交并推送修正、构建 GodotClient；扩展现有 UI audit 覆盖每个状态的中文文案与英语精确回退；在 `UITestScene` 中渲染代表性的复活/交易限制/书页/套装预览并截图；逐张审图、剥离 PNG 元数据并核对像素；退出并删除临时 XDG、日志和截图源文件。若缺少所需 System.db 定义，逐项标记 `SKIPPED`，不得用服务器持久化数据补齐。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| TOOLTIP-STATUS-CN-01 | 对每个固定状态 formatter 传入中文模式。 | 所有用户可见状态为中文，无英文消息片段。 | UI audit 逐项断言与源码映射表。 |
| TOOLTIP-STATUS-EN-02 | 对同一输入调用英文回退。 | 输出与现有英文原文一致。 | UI audit 精确字符串断言。 |
| TOOLTIP-STATUS-PREVIEW-03 | 由内存 ItemInfo/ClientUserItem 状态构造预览 DXLabel。 | 复活、限制交易/出售、空插槽、套装和书页状态使用中文文案，文本完整可见。 | Xvfb 1280×960 下审阅后的 750×450 裁剪图；应用 viewport 为 800×600。 |
| TOOLTIP-STATUS-ISOLATION-04 | 退出场景并核对临时目录。 | 没有 ServerCore、登录会话、用户数据库或持久化变化。 | 脱敏隔离结论，不公开日志或数据库。 |

每项标记 `PASS`、`FAIL`、`BLOCKED` 或 `SKIPPED`。报告交付到 `reports/zircon/classic-ui-chinese/2026-12-04-tooltip-dynamic-status-r01/`。