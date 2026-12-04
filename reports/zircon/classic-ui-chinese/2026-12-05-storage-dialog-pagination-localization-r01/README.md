# 玩家仓库分页：实屏验证结果 r01

日期：2026-12-05  
结果：**BLOCKED（P01 未达成；P02/P03 未执行）**  
计划：[玩家仓库分页计划](../../../../plans/zircon/storage-dialog-pagination-localization.md)  
源码：`fix/npc-dialog-layout-20261202`，运行时代码 `6d79375bcc378baf3bb22a8c75fd56e0750701c5`；覆盖台账文档提交 `84dfedae8cc700341a08c525cc5049680c4b1f7d`。

## 隔离与 fixture

- 独立临时 worktree、ServerCore 输出根、只读 `System.db` 副本、临时 `Users.db`；ServerCore 仅监听 loopback。
- 普通账号经客户端 GUI 注册/登录；角色 `StorageProbe` 经 GUI 创建。
- 停服后以仓库内 `CharPosSetter` 只把该角色放到当前 System.db 已登记 NPC #24 避难所杂货商旁 `(MapIndex 5, 395,116)`，读回位置一致。
- 一次性 `MasterPassword` 会话仅用于 `@make`：13 次命令均返回“获得”系统行（蚂蚁卵、蓝/绿/红/黄色立方体、蓝/绿/红/黄色宝珠、蓝/绿/红/黄色小饰品）。
- 随后停服，将 13 件已生成物品放入临时账号仓库槽位 0–12，读回 13 条 `UserItem`、槽位与名称一致；清空 `MasterPassword` 并重启。验收阶段只用普通邮箱账号登录。

## 阻塞点

NPC #24 的菜单可正常打开，正文与五个选项均为中文。点击「寄存」/「取回」链接后，客户端日志记录 `[NPCLegacy] button id=1 observer=False`（确实发送了 `C.NPCButton`），但画面仍停在原菜单，`S.NPCStorage` 未触发，F1001 仓库窗没有打开。

System.db 中该 NPC 的页面树为 `main → storage#func:storage`（含 `ACTION Storage`）与 `main → PreGetback#func:storage`（同样含 `ACTION Storage`），按钮 id 1 指向 storage 页。也就是说数据侧存在可达的 Storage 页，但本轮运行的客户端/服务端组合没有推进到该页；原因未定位，按计划记录为 BLOCKED，没有伪造服务响应、GM 发页或网络包。

因此 P01（第一页 12 件 + 中文标题）未取得，P02（翻页到第 13 件）与 P03（翻页后停服对照）未执行。

## 已取得的中文界面证据

- NPC 菜单正文与「寄存/取回/仓库 密码 管理/任务/结束」五个选项均为中文，无可辨 Hangul。
- 该 NPC 未被推进到 F1001，所以本轮没有把仓库分页计入已验。

## 数据终态

测试结束后已停止全部临时进程并删除临时根目录；没有对现有 `Debug/ServerCore`、远端服或 `login_game.sh all` 读写。临时库中的 13 件 fixture 物品随临时目录一并丢弃。

## 结论

仓库分页仍需在能实际触发 `S.NPCStorage` 的环境复测。下一步应先在源码侧定位 NPCButton → NPCCall → `ACTION Storage` 的断点（例如 `Player.NPC`/`NPCPage` 状态是否在按钮包到达时已被清空），再重跑本计划；在此之前保持未验状态。
