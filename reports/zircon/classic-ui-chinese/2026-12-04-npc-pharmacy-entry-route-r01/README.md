# 医神药房菜单进入购买页：实屏验收

- 日期：2026-12-04，UTC
- 用例：医神 #214 的真实 NPC 菜单进入购买商品页
- 结果：`PASS`
- 客户端与服务端源码：Zircon `fix/npc-dialog-layout-20261202`，提交 `c612b68a491cbf7b31c39da8942a23e322af5a08`；本轮未修改客户端源码
- 平台/客户端：Linux 6.12.108 x86_64，Godot 4.6.3 Mono PC 经典 UI，800×600，中文
- 服务端：同一源码提交构建的临时 ServerCore
- 测试数据：合成账号、合成角色 `RouteProbe`；凭据不写入报告

## 隔离条件

- ServerCore 使用临时输出根和临时 `Users.db`，System.db 为只读副本。
- 游戏和用户统计端口仅绑定回环地址；客户端连接 `127.0.0.1`。
- 运行结束后服务端和客户端停止；报告不公开端口、PID、临时路径、原始日志或数据库。

## 静态路径前置核对

System.db 只读审计确认：

- NPC #214 `医神` 的入口页为 37331。
- 入口页按钮 ID 1 指向页 37332。
- 页 37332 的 `DialogType=BuySell`，包含 13 件有效商品。
- NPC 所在地图为 `5_003`（药房），坐标 `(13,17)`。

静态映射只作为路径预期，未代替客户端验收。

## 实屏步骤与结果

| 用例 | 操作 | 结果 |
|---|---|---|
| T01 | GUI 注册并登录临时账号，创建 `RouteProbe`，进入游戏 | `PASS`；ServerCore 记录 StartGame 成功，客户端收到 `Result=Success` 并进入世界 |
| T02 | 游戏内使用 GM 传送到 `5_003 13 17` | `PASS`；客户端加载 `5_003`，收到 NPC `医神`，日志记录对象格 `(13,17)` |
| T03 | 点击医神 NPC 身体 | `PASS`；客户端记录 `NPCLegacy call object=2801`，收到 `NPCResponse`，显示入口菜单 |
| T04 | 点击菜单中黄色链接文字“购买”（点击范围内的“购买”，不点击其后的普通文字“药品”） | `PASS`；客户端记录 `NPCLegacy button id=1 observer=False`，随后收到 `NPCResponse`，进入 BuySell 商品页 |
| T05 | 观察购买页但不点击商品 | `PASS`；首屏显示 5 行商品和页面正文“出门在外时，多带上些药品心里才踏实。”，未出现购买确认 |
| T06 | 停止服务并读回临时库 | `PASS`；最终状态为 1 个账号、1 个角色、3 件物品、金币 0、邮件 0。客户端日志中有 `NPCCall`、`NPCButton id=1` 和响应，无 `NPCBuy`/`NPCSell`；本轮只导航到商品页，没有执行购买 |

## 证据

- [医神入口菜单](screenshots/NPC-pharmacy-entry-menu-zh-800x600.png)：入口菜单与黄色“购买”链接。
- [购买页](screenshots/NPC-pharmacy-buy-page-zh-800x600.png)：服务端按钮跳转后的真实商品面板，首屏 5 行。

截图经过视觉检查：无账号、凭据、私人资料、内部连接信息或购买完成提示。

## 结论

医神药房的真实入口链路已通过：地图 NPC → `NPCCall` → 入口页 → `NPCButton id=1` → 页 37332 → `NPCGoodsPanel`。本轮只验证进入和显示商品，不验证购买动作。
