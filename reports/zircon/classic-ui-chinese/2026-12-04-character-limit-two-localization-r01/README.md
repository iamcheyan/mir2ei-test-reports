# 经典账号两角色上限提示：实屏验收

- 日期：2026-12-04，UTC
- 结果：`PASS`
- 客户端与服务端源码：Zircon `fix/npc-dialog-layout-20261202`，提交 `9238761ae536cd8a7612f9da1579aed63c70c7d7`
- 平台/客户端：Linux 6.12.108 x86_64，Godot 4.6.3 Mono PC 经典 UI，800×600，中文
- 测试数据：临时 Users.db 中的合成账号与两个合成角色 `LimitOne`、`LimitTwo`；凭据未写入报告
- 计划：[经典账号两角色上限验证计划](https://github.com/iamcheyan/mir2ei-test-reports/blob/zircon-mail-notfound-errors-2026-12-04/plans/zircon/character-limit-two-localization.md)

## 隔离条件

- ServerCore 从临时 Git worktree 构建并运行在临时输出根，System.db 使用只读副本，Users.db 为临时数据。
- 服务端仅绑定回环地址，客户端只连接本地服务；账号和角色均通过客户端 GUI 创建。
- 停服后从临时 Users.db 读回角色数；测试结束后客户端、服务端、Xvfb 与临时 worktree 均已清理。
- 报告不包含端口、PID、临时路径、原始日志或数据库。

## 实屏步骤与结果

| 用例 | 操作 | 结果 |
|---|---|---|
| T01 | GUI 注册账号并创建 `LimitOne` | `PASS`；客户端收到建角成功响应 |
| T02 | 在同一账号下创建 `LimitTwo` | `PASS`；客户端与服务端均记录角色数为 2；经典选角场景显示两个角色槽位 |
| T03 | 两个角色都存在时点击“创建角色” | `PASS`；F51 本地上限检查弹出“您可以为每个单独的帐号建立两个角色。”；确认后回到选角页，没有出现第三个建角表单，客户端未再发送 `NewCharacter` |
| T04 | 停服后读回临时库 | `PASS`；`ACCOUNT_COUNT=1`、`CHARACTER_COUNT=2`、`ACCOUNT_CHARACTERS=2`、`MAIL_COUNT=0` |

## 证据

- [双角色选角页](screenshots/CHARACTER-limit-two-slots-zh-800x600.svg)：经典选角场景中的两个角色槽位。
- [两角色上限提示](screenshots/CHARACTER-limit-two-dialog-zh-800x600.svg)：完整中文提示正文与确认按钮。
- [确认后选角页](screenshots/CHARACTER-limit-two-return-select-zh-800x600.svg)：提示关闭后仍在选角页，没有第三个角色编辑表单。

截图逐张检查：无凭据、账号 ID、私人资料或内部连接信息；角色名均为合成数据。SVG 中嵌入的是未经裁切的原始 800×600 客户端 PNG 像素。

## 结论

经典 EI 选角页在两个角色槽位都占用时阻止第三次建角，并正确显示中文上限提示。提示关闭后角色数仍为 2。
