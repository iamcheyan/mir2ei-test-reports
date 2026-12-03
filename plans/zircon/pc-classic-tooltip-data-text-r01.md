# 测试计划 · Zircon / PC 物品提示 / 数据库描述与套装名称 r01

- 目标与范围：审计当前 System.db 的物品描述、套装名称和套装部件名称。只读盘点发现 500 个 ItemInfo 中仅 4 个不同的非空 `Description`，内容均为中文；保留数据库原文。5 个 `SetInfo.SetName` 为英文，计划用现有部件名译词建立集合映射：Ancient Kingdom→古王国、Gale Set→狂风、Life Stealing→虹魔、Summoning→记忆、Vigor→魔血；`AppendSetInfo` 的部件名使用现有 `ItemInfo.Local()` 映射。英文/日文回退保留原值，不写 System.db。
- 对应源码或分支：`fix/npc-dialog-layout-20261202`；`LocalizedName` 的 db_names.json 客户端映射、`GameScene.AppendSetInfo` 和 `UITestScene --ui-audit`。不更改数据库存储内容。
- 测试环境、客户端数量、角色与数据准备：本地 Linux；两次顺序启动 Godot 4.6.3 .NET `UITestScene --ui-audit`，分别 `--lang CHINESE` 与 `--lang ENGLISH`；Xvfb 桌面 1280×960，应用 viewport 800×600。两次均使用全新临时 XDG 目录和只读临时 `Data/System.db` 副本；不启动 ServerCore、不登录、不使用用户数据库。
- 执行顺序、分工及前置条件：审查 5 个套装及其 ItemInfo 成员名映射；实现 `SetInfo` 名称查表，并将套装部件行接入现有 ItemInfo 名称映射；扩展 UI audit 对全部 set names/parts 做中英文回退比较、核对 4 个 Description 原文保持中文；构建并推送客户端；分别运行中文和英语审计，截取中文套装 tooltip 预览，逐张审图并剥离 PNG 元数据；核对只读隔离后清理临时目录。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| TOOLTIP-DATA-CN-01 | 中文模式遍历所有 SetInfo 与其 Items。 | 5 个 SetName 和所有有翻译的套装部件显示中文；ItemInfo.Description 仍为原有中文文本。 | UI audit 数量、映射与 description 检查摘要。 |
| TOOLTIP-DATA-EN-02 | 英语模式对同一批套装/部件重复审计。 | SetName 和 ItemName 与原始数据逐字一致。 | 英语 UI audit 精确回退比较。 |
| TOOLTIP-DATA-PREVIEW-03 | 用真实 System.db SetInfo 构造套装属性预览。 | 套装名、部件名、属性标题均清晰可读，无裁切或个人资料。 | Xvfb 1280×960 下 800×600 应用 viewport 的脱敏裁剪图。 |
| TOOLTIP-DATA-ISOLATION-04 | 两次客户端退出后核对数据库副本。 | 只读副本未变；没有服务端、登录或用户数据库。 | 脱敏权限/内容核验摘要。 |

每项标记 `PASS`、`FAIL`、`BLOCKED` 或 `SKIPPED`。报告交付到 `reports/zircon/classic-ui-chinese/2026-12-04-tooltip-data-text-r01/`。