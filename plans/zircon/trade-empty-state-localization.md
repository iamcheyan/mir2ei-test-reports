# 双人交易请求与空交易窗：实屏验证计划

- 目标与范围：在经典 PC 客户端中通过真实服务器请求打开双人交易邀请，再接受并查看空交易窗的中文标题、双方栏位、金币标签与确认按钮。不开物品格、不输入金币、不点击确认；最后关闭窗口。
- 对应源码版本或分支：Zircon `fix/npc-dialog-layout-20261202`，提交 `6d79375bcc378baf3bb22a8c75fd56e0750701c5`。
- 测试环境、客户端数量、角色与数据准备：临时 Git worktree 和 ServerCore 输出根；System.db 只读副本、临时 Users.db；服务端仅绑定 `127.0.0.1`。两个 GUI 注册的合成账号/角色 `TradeOne`、`TradeTwo`。仅为传送使用临时 MasterPassword 登录取得 TempAdmin；MasterPassword 与账号凭据均放权限 0600 临时文件，只在客户端 GUI 输入，不放命令行或报告。
- 执行顺序、分工及前置条件：核对 ServerCore cwd、回环监听和临时数据库路径；GUI 注册两个账号并创建角色；一个客户端用临时 master 登录 `TradeOne`，另一个用普通账号登录 `TradeTwo`；开始游戏后仅通过 loopback GM 命令将两人安排到相邻格并使其面对彼此；TradeOne 按经典交易入口请求，TradeTwo 接受；检查请求对话框和空 TradeDialog；不添加物品、不输入金币、不确认交易；关闭窗口、停服并读回临时库。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| T01 | TradeOne 请求与 TradeTwo 交易 | TradeTwo 收到“TradeOne 请求交易”提示，接受/拒绝按钮可见 | 请求对话框截图与脱敏请求/回包摘要 |
| T02 | TradeTwo 接受请求 | 两端打开空 TradeDialog，显示中文标题/栏位/金币/确认文案；无物品、无金币报价 | 两端至少一张空交易窗截图 |
| T03 | 不确认交易并关闭窗口 | 无交易完成包；停服后两角色物品/金币无交换，Users.db 邮件数不变 | 只记录最终计数与未发送确认结果 |

T01/T02 需真实双客户端请求与服务端回包；静态控件预览不算通过。任何购买、物品添加或交易确认均禁止。隔离条件无法证明时记录 BLOCKED。报告交付到 `reports/zircon/classic-ui-chinese/2026-12-04-trade-empty-state-localization-r01/`。