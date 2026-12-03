# Zircon PC 经典物品提示：训练、精炼与宝石类别 r01

- 执行日期和时区：2026-12-04，JST（HX90）。
- 客户端源码 SHA：`6e52fd5c5cffabdc599f433f62051688075e5a91`；GodotClient build 6 warnings / 0 errors。
- 平台、版本、测试模式和数据类型：Linux、Godot 4.6.3 .NET、`UITestScene --ui-audit --lang CHINESE`；Xvfb 根画布 1280×960。临时 XDG 用户目录；只读载入客户端 `System.db` 定义，不启动 ServerCore、不登录账号、不打开用户数据库。
- 前序结果：[ItemType 中文化报告 r01](https://github.com/iamcheyan/mir2ei-test-reports/blob/zircon-item-type-localization-2026-12-04/reports/zircon/classic-ui-chinese/2026-12-04-item-type-localization-r01/README.md)。
- 对应计划：[训练/精炼与宝石类别提示计划](../../../../plans/zircon/pc-classic-tooltip-training-gems-r01.md)。

| 用例 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|
| TOOLTIP-TRAINING-CN-01 | 用真实 System.db Weapon 与 Necklace 定义，在内存构造普通训练态和 Refinable 态物品。 | Weapon/Accessory 等级、训练进度与可精炼状态显示中文；英文仍沿用原格式。 | Weapon 显示“武器等级”“武器修炼进度”“可精炼”；Necklace 显示“项链等级”“项链修炼进度”“可精炼”。英语测试仍得到 `Weapon Level`、`Weapon Training Points`、`Ready for Refine` 与对应 Necklace 文案。 | PASS | `[UIItemTooltipLocaleAudit] PASS stat/type/training/gem/cooldown labels follow UI language`。 |
| TOOLTIP-GEM-CN-02 | 遍历 SocketGem Shape 0–4 与未知值，并检查中英文回退。 | 中文类别是穿刺、武器、防具、诅咒、重置及未知；英语保留 Piercing、Weapon、Armour、Curse、Reset、Unknown。 | 五个已知 Shape 和默认未知分支的中文/英语结果均匹配。 | PASS | 既有 UI audit 的枚举断言。 |
| TOOLTIP-TRAINING-PREVIEW-03 | 将真实 Weapon ItemInfo 经 tooltip builder、训练格式化器与 DXLabel 渲染到 UITestScene。 | 预览包含武器等级、训练进度、可精炼状态和宝石类别。 | `[UIItemTooltipPreview] PASS training/refine/gem labels`；`[UIItemHoverAudit] PASS name/type/part/expiry/locked + per-line palette`。 | PASS | [训练与宝石类别预览](screenshots/tooltip-training-gem-preview-500x260.png) |
| TOOLTIP-TRAINING-ISOLATION-04 | 退出审计场景并核对运行进程与写入范围。 | 无服务器会话、账号、角色或用户数据写入。 | 未启动 ServerCore；客户端只读载入 ItemInfo，只有临时 XDG 日志、缓存和审计预览。 | PASS | 本地进程与临时目录检查；不公开原始日志或 System.db。 |

## 截图与隐私检查

公开图是 UITestScene 1280×960 捕获的 tooltip 预览区域裁剪图；PNG 元数据已剥离，公开裁剪图与源图对应区域的解码像素 SHA-256 一致。逐张审核确认类型、训练、精炼和宝石文案完整可见，无账号凭据、个人资料、外部聊天或连接信息。测试物品名称来自只读游戏 System.db，没有用户数据。

## 本轮覆盖范围

训练文案覆盖武器与饰品的等级、训练进度、Refinable 状态；宝石类型覆盖 Shape 0–4 与未知值。复活倒计时、Fragment 名称、交易限制、Cannot be Repaired/Refined 等其他英文动态行尚未在本轮处理，继续列入后续覆盖。