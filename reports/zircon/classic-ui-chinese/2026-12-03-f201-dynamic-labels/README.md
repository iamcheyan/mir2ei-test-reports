# Zircon F201 动态属性标签中文化复测

- 执行日期和时区：2026-12-03，JST（HX90）。
- 客户端与服务端源码 SHA：Godot 客户端 [`c4f0c0bf07`](https://github.com/iamcheyan/Zircon-Godot/commit/c4f0c0bf0720ae466f6a848140c7e7bfc71aab24)；ServerCore 只用于 loopback 状态，不修改。
- 平台、版本、测试模式和数据类型：HX90/Linux；Godot 4.6.3、.NET 10；PC `--legacy-ui`、800×600；一个合成普通账号及 CaptionAudit 角色、一次性隔离 Users.db 副本。
- 对应计划与前序报告：[F201 标签计划](../../../../plans/zircon/f201-character-caption-localization.md)；[F700/F201/F950 固定标签覆盖记录](../2026-12-03-f700-f201-f950/README.md)。
- 本次结论：中文经典角色状态面板将 `LEVEL / HP / MP` 显示为“等级 / 生命 / 魔法”；英文映射仍保留原标签。安全区角色数值可读且数据库状态不变。

| 用例 | 类型 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|---|
| F201-CAPTION-ZH-01 | 实机 | 普通角色进入游戏，按 W 打开角色状态窗，点击 F200/F201 切换钮。 | 标签为“等级/生命/魔法”；数值行仍可读；无 LEVEL/HP/MP 残留。 | F201 显示“等级1 / 生命52/52 / 魔法17/17”，截图中未见原英文字样。 | PASS | [F201 安全区角色面板](screenshots/f201-status-zh.png) |
| F201-CAPTION-EN-01 | 自动化映射 | `UITestScene --character-audit` 检查中文与英文标签数组。 | 中文映射正确；非中文保留 LEVEL/HP/MP。 | `UICharacterCaptionAudit` PASS，`UICharacterAudit` 布局与属性检查 PASS。没有启动英文语言客户端实屏。 | PASS（自动化） / SKIPPED（英文实屏） | 自动化输出留在执行端。 |
| F201-CAPTION-NOOP-01 | 实机 + 隔离数据库 | 只打开角色窗、切换一次视图；停服后读回隔离 Users.db。 | 不装备/使用物品，不改变金币。 | 读回 `Admin=False`、物品数 0、金币 1,000；角色仍存在。 | PASS | 停服后隔离数据库脱敏摘要，不公开数据库文件。 |
| F201-SETUP-01 | 环境重试 | 准备等级 1 普通角色和安全区位置。 | 截图显示未死亡、HP/MP 在正常范围。 | 首次将角色放在地图 5 时截图显示 HP `-1/52`，不用于验收；重新定位到 Bichon Town 安全区并按该等级 BaseStat 重置值，复测显示 `52/52` 和 `17/17`。 | FAIL → 重试 PASS | 只公开通过后的安全区截图。 |
| F201-BUILD-01 | 构建 / 自动化 | 构建 GodotClient 并运行角色审计。 | 编译成功，中文/英文标签映射断言通过。 | 初次构建因 CharacterDialog 缺少 ChineseMessages 命名空间引用失败；添加引用后 build 成功（6 warnings、0 errors），专项 UI audit PASS。 | FAIL → 修复后 PASS | 原始编译输出不公开。 |

## 截图和证据

截图从 800×600 客户端窗口裁剪到角色面板。逐张检查画面：只有 CaptionAudit 合成角色及 F201 游戏值，无登录表单、账号凭据、真实个人资料或聊天。PNG 不含 EXIF/文本元数据；隔离 Users.db 与原始日志没有上传。

## 问题、阻塞和复测

- 修改前截图发现 LEVEL/HP/MP 是 CharacterDialog 运行时标签，不在 F201 背景帧像素中；本轮已覆盖并复测。
- 其他动态标签、登录结果、全量 EI 帧和窗口状态仍待继续盘点；英文模式只做映射断言，实屏语言切换未验。
