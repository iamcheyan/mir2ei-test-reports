# 测试计划 · Zircon / PC 经典界面 / HelpDialog 动态内容中文化

- 目标与范围：审计经典客户端可达的 HelpDialog（H 键或 MenuDialog“帮助”入口）中当前 System.db 的 `HelpInfo.Title/Description`、`HelpPageInfo.Title`、`HelpItemInfo.Title/Content`。中文态覆盖所有可见主题、分页标题与正文；英文态逐字保留数据库原文。客户端显示层查表，不改 System.db 或共享定义。
- 文本格式：`HelpSectionRow` 会移除 `{文字:颜色}` 标记并显示标记前的文字；中文映射须保留格式边界和顺序，译文仅替换可见文字片段。固定窗口标题继续使用既有 `Lang` 资源。
- 对应源码版本或分支：Zircon `fix/npc-dialog-layout-20261202`，计划基线 SHA `5b77e7f690c08134ef4fcf9bbe063903b3e8b0b8`；实际测试源码 SHA 在报告中记录。
- 测试环境、客户端数量与数据准备：Linux；一个 Godot UI 审计进程，窗口 800×600，不启动 ServerCore、不登录、不连接服务端。中文/英文分别使用全新临时 XDG 目录与只读 System.db 副本，设置 `MIR3_EI_ROOT` 指向临时资源根。只读清点确认 HelpInfo、HelpPageInfo、HelpItemInfo 均为 0；不构造或写入假数据库内容，本轮只验 HelpDialog 可达的空态与固定文案。
- 执行顺序、分工及前置条件：先推送本计划，再提交并构建客户端审计改动；分别运行中文/英文空态断言并打开真实 HelpDialog 控件，确认 H 键和菜单入口仍指向同一窗口。逐张审阅截图后停掉 Godot/Xvfb，比较数据库副本校验和并清理临时目录。不得触发服务端操作或写库。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| HELP-ZH-01 | 中文态加载当前 System.db 并遍历帮助数据集合。 | HelpInfo/HelpPageInfo/HelpItemInfo 条数均为 0；HelpDialog 显示“帮助 / 当前没有可用的帮助内容。”；不得宣称有动态帮助正文映射。 | 数据条数断言与中文空态截图。 |
| HELP-EN-01 | 英文态加载相同数据库。 | 数据集合仍为空；标题和空态消息逐字使用 EnglishMessages。 | 英文回退断言与裁剪截图。 |
| HELP-UI-01 | 在离线 UI 预览中打开 HelpDialog，并检查 H 键、MenuDialog 帮助入口的绑定目标。 | 可达入口对应同一窗口；中文/英文空态完整可读，无背景烘焙英文、裁切或重叠。 | 逐张复核的 800×600 中文/英文窗口截图。 |
| HELP-NOOP-01 | 两种语言态退出后检查进程与只读副本。 | 无 ServerCore、Users.db、服务端连接或帮助数据修改；System.db 哈希未变，临时目录清理完成。 | 副本权限/校验和摘要与进程停止记录。 |

PASS 要求 HelpInfo、HelpPageInfo、HelpItemInfo 空集合断言和两种语言的 HelpDialog 固定空态文案通过；当前库无动态帮助内容，报告不得将 UI fixture 或固定文案表述为数据映射覆盖。截图不含凭据、聊天或个人资料。
