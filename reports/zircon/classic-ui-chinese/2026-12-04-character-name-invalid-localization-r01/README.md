# 建角非法角色名提示：实屏验收

- 日期：2026-12-04，UTC
- 结果：`PASS`
- 客户端与服务端源码：Zircon `fix/npc-dialog-layout-20261202`，提交 `857440a8d1cb54c73c1b31be2aded60d25f5ef68`
- 平台/客户端：Linux 6.12.108 x86_64，Godot 4.6.3 Mono PC 经典 UI，800×600，中文
- 测试数据：临时 Users.db 中的合成账号与合法角色 `NameProbe`；凭据未写入报告
- 计划：[建角非法角色名验证计划](https://github.com/iamcheyan/mir2ei-test-reports/blob/zircon-mail-notfound-errors-2026-12-04/plans/zircon/character-name-invalid-localization.md)

## 隔离条件

- ServerCore 从临时 Git worktree 构建并运行在临时输出根；System.db 为只读副本，Users.db 为临时数据。
- 服务端只绑定回环地址；账号、合法角色创建与非法名称提交均通过客户端 GUI 完成。
- 停服后读回临时 Users.db；客户端、服务端、Xvfb 与临时 worktree 已停止并清理。
- 报告不含端口、PID、临时路径、原始日志或数据库。

## 实屏步骤与结果

| 用例 | 操作 | 结果 |
|---|---|---|
| T01 | GUI 注册账号并创建合法角色 `NameProbe` | `PASS`；客户端收到建角成功响应 |
| T02 | 建角界面提交合成非法名 `Bad!Name` | `PASS`；服务端返回 `NewCharacterResult.BadCharacterName`；客户端显示“此角色名不正确。”并保留建角面板 |
| T03 | 确认错误提示并停服读回临时库 | `PASS`；错误关闭后仍在建角面板，输入框清空；临时库只有 1 个角色，未创建非法名称角色 |

## 证据

- [非法角色名错误提示](screenshots/CHARACTER-name-invalid-dialog-zh-800x600.svg)：真实客户端 EI 错误对话框与中文正文。
- [错误提示关闭后](screenshots/CHARACTER-name-invalid-return-create-zh-800x600.svg)：仍留在建角面板，未跳回选角或进入游戏。

截图逐张检查：无账号凭据、账号 ID、私人资料或内部连接信息；`NameProbe` 与 `Bad!Name` 均为合成测试值。SVG 中嵌入的是未经裁切的原始 800×600 客户端 PNG 像素。

## 结论

非法角色名由 ServerCore 拒绝，经典 EI 界面显示中文提示“此角色名不正确。”；失败后停留在建角流程，角色记录数保持 1。
