# 测试计划 · Zircon / PC 物品提示 / 训练与镶嵌宝石文案 r01

- 目标与范围：将物品 tooltip 中武器/饰品等级、训练进度、可精炼状态，以及 SocketGem 的五种类别名中文化；英文模式保持现有文本。复活、碎片、交易限制、其它统计属性不在本轮范围。
- 对应源码或分支：`fix/npc-dialog-layout-20261202`；使用 `GameScene.AppendTrainingInfo` 与 `GemTypeName` 的生产格式化路径，扩展现有 `UIItemTooltipLocaleAudit` 和 tooltip 预览。报告记录实际客户端提交 SHA。
- 测试环境、客户端数量、角色与数据准备：HX90/Linux；Godot 4.6.3 .NET PC 测试场景 `UITestScene --ui-audit --lang CHINESE`，Xvfb 1280×960；全新临时 XDG 配置目录；只读加载客户端 `System.db`。内存中构造 `ClientUserItem`，不启动 ServerCore、不登录、不打开用户数据库。`System.db` 中需有 Weapon 定义，训练经验表需可读；缺少则记录 `BLOCKED`。
- 执行顺序、分工及前置条件：先写入并推送代码，构建 GodotClient；运行 UI audit，对 Weapon/Accessory 的等级、训练进度、可精炼文本及宝石 Shape 0–4 的中文/英文回退逐项断言；在 `UITestScene` 中将生产 formatter 输出渲染为 DXLabel 预览并截图；审核图片无凭据、用户数据或裁切，剥离元数据并确认像素一致；退出后删除临时 XDG、日志及截图源文件。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| TOOLTIP-TRAINING-CN-01 | 用真实 System.db Weapon 定义构造 Level 0 的内存物品，并分别设置普通训练态与 Refinable 态。 | 中文显示“武器等级”“武器修炼进度”“可精炼”，不出现 `Weapon`、`Training Points` 或 `Ready for Refine`。 | `[UIItemTooltipLocaleAudit] PASS` 和 `UITestScene` tooltip 预览截图。 |
| TOOLTIP-GEM-CN-02 | 遍历 SocketGem Shape 0–4，并检查 English fallback。 | 中文类别依次为穿刺、武器、防具、诅咒、重置；英语仍返回 Piercing/Weapon/Armour/Curse/Reset。 | UI audit 结果与截图中的宝石类别预览行。 |
| TOOLTIP-TRAINING-ISOLATION-03 | 退出场景并检查进程、XDG 与数据库访问。 | 无 ServerCore、账号/角色或用户数据库访问；临时配置与缓存可清理。 | 脱敏隔离结论，不公开数据库、日志或内部路径。 |

每项标记 `PASS`、`FAIL`、`BLOCKED` 或 `SKIPPED`。公开报告目录为 `reports/zircon/classic-ui-chinese/2026-12-04-tooltip-training-gem-localization-r01/`。