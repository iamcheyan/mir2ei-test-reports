# Zircon PC 经典登录账号密码标签中文化

- 执行日期和时区：2026-12-03，JST（HX90）。
- 客户端与服务端源码 SHA：Godot 客户端 [`fea956053f`](https://github.com/iamcheyan/Zircon-Godot/commit/fea956053f1bada70ee8f0f810666c4de375626d)；本用例没有启动服务端。
- 平台、版本、测试模式和数据类型：HX90/Linux；Godot 4.6.3、.NET 10、PC `--legacy-ui`、800×600；空字段登录页；临时 XDG 目录，无有效测试账号或服务器连接。
- 对应计划与前序报告：[登录标签计划](../../../../plans/zircon/pc-classic-login-chinese-labels.md)；[经典 UI 覆盖报告](../2026-12-03-f700-f201-f950/README.md)。
- 本次结论：中文经典登录页以“账号/密码”替代 F2 底图中的 `ID/PASSWORD`；英文模式仍显示原标签，字段位置与输入行为未改。

| 用例 | 类型 | 操作步骤 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|---|
| LOGIN-ZH-01 | 实机 | 打开空字段的中文经典登录页。 | 显示“账号/密码”，无 ID/PASSWORD 残字，字段边框、位置不变。 | 两个字段为空，标签“账号/密码”可读，边框位置与英文模式一致。 | PASS | [中文空字段页](screenshots/login-chinese-empty.png) |
| LOGIN-EN-03 | 实机 | 英文模式打开同一经典登录页。 | 保留 ID/PASSWORD。 | 两标签保留英文；字段为空。 | PASS | [英文空字段页](screenshots/login-english-empty.png) |
| LOGIN-EMPTY-02 | 实机输入守卫 | 两个字段为空时点“登录”。 | 未连接时按钮禁用，点击不提交登录包，界面状态不变。 | 屏幕仍在登录页、字段为空，状态为“无法连接服务端”；按钮处于断连禁用态，未建立会话或提交登录。该操作不覆盖服务器可连接时的空字段校验。 | PASS（断连守卫） / SKIPPED（连接状态下空字段提交） | [点击后的登录页](screenshots/login-disabled-empty-click.png) |
| LOGIN-UI-CHECK | 构建 / 自动化 | 构建 GodotClient 并运行既有 `UITestScene --ui-audit`。 | 无编译错误，现有 UI disabled-input audit 通过。 | Build 0 errors、6 warnings；`UIAudit` 与 16 项 UI audit PASS，含 `UIDisabledInputAudit`。该通用审计不单独断言 F2 文案。 | PASS | 原始日志留在执行端。 |
| LOGIN-CAPTURE-SETUP | 隐私检查 | 首次启动后检查空字段截图。 | 发布截图无账号值或密码。 | 首次运行的客户端自动填入已有保存值，初始截图已删除、不上传；随后通过正常 UI 清空两字段，重新截图并逐张审核。无口令经命令行传递，也未连接可登录的服务器。 | FAIL → 清理后复测 PASS | 只发布清空后的三张图。 |

## 截图和证据

三张 800×600 最终截图均逐张审核。账号与密码字段为空，无邮箱、口令、令牌、真实个人资料或外部聊天。第一次自动填充的捕获图未公开。

## 问题、阻塞和复测

- 英文 F2 标签原本烘焙在 Interface1c F2 底图。中文路径保留两个输入框边框像素并覆盖标签；英文路径和控件回调不变。
- 登录按钮在断连状态下禁用，因此本轮只验证禁用按钮不提交登录，并将“连接服务器后提交空字段”的用例标为 `SKIPPED`。
- Godot 包装脚本选择了 .NET 8，本机程序集需要 .NET 10；使用同一 Godot 可执行文件和 `DOTNET_ROOT` 指向 .NET 10 后完成构建与 UI audit。