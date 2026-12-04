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

偏差：计划要求“通过 NPC 正常界面存入仓库”，实际是停服后用临时 MirDB 会话把 13 件已生成物品直接写入临时账号的仓库槽位（0–12）并读回校验。原因是该 NPC 的寄存入口本身没能推进到 F1001（见下节）。写入只发生在一次性临时库，未触及现有库。

## 阻塞点

NPC #24 的菜单可正常打开，正文与五个选项均为中文。整轮只出现过一次 `[NPCLegacy] button id=1 observer=False` 客户端日志；此后在同一菜单上的多次点击都没有再产生该日志，画面也一直停在原菜单，`S.NPCStorage` 未触发、F1001 未出现。这说明后续点击很可能没有命中 NPC 正文里的链接热区（该链接只覆盖 `[寄存:1]` 锚点本身，不是整行文字），而不是服务端拒绝了按钮包。

System.db 中该 NPC 的页面树为 `main → storage#func:storage`（含 `ACTION Storage`）与 `main → PreGetback#func:storage`（同样含 `ACTION Storage`），按钮 id 1 指向 storage 页；数据侧存在可达的 Storage 页。单一按钮包发出后未观察到后续页，究竟停在客户端命中还是服务端推进，**本轮证据不足以区分**，因此按计划记为 BLOCKED，未伪造服务响应、GM 发页或网络包。

静态复核（源码 `9d745c521fb5c384b4983364ef02a03006d68d9c`）确认链路两端都没有拒绝分支：

- 服务端 `NPCObject.NPCCall` 在 `DoActions` 里遇到 `NPCActionType.Storage` 直接 `ob.Enqueue(new S.NPCStorage { ObjectID = ObjectID })`，随后若页面 `Say` 为空会沿 `SuccessPage` 继续。
- 客户端 `GameScene` 把 `S.NPCStorage` 接到 `OnJournalNpcStorageOpened`，它无条件调用 `OpenNpcStorage()`；后者只做 `WindowManager.Open(_storageDialog, _uiLayer)` 与 `RefreshStorage()`，没有额外 gate。
- 经典模式下 `ApplyLegacyCoreTestLayouts()` 已对 `_storageDialog` 调用 `ApplyLegacyTestWindow`，即窗口本就切成 GameInter F1001 的 205×205 紧凑布局。

也就是说，只要 `C.NPCButton` 真正到达，`S.NPCStorage` 与 F1001 都不会被拦住。整轮只出现一次 `button id=1`，与“后续点击没命中链接”一致：`[寄存:1]物品`、`[取回:2]寄存的物品` 这类文本的链接热区只覆盖方括号里的锚点，后缀是普通文字，点偏了不会发包。仓库里现成的 `ClickNpcLink()` 正是按 `NPCTextControl.ButtonAreas` 里该 Id 的首个字形矩形中心点击，可作为下一轮的确定性点击手段。

因此 P01（第一页 12 件 + 中文标题）未取得，P02（翻页到第 13 件）与 P03（翻页后停服对照）未执行。

## 已取得的中文界面证据

- NPC 菜单正文与「寄存/取回/仓库 密码 管理/任务/结束」五个选项均为中文，无可辨 Hangul。
- 该 NPC 未被推进到 F1001，所以本轮没有把仓库分页计入已验。

## 数据终态

测试结束后已停止全部临时进程并删除临时根目录；没有对现有 `Debug/ServerCore`、远端服或 `login_game.sh all` 读写。临时库中的 13 件 fixture 物品随临时目录一并丢弃。

## 结论

仓库分页仍需复测。下一步应在菜单打开时先确认链接锚点（`[寄存:1]` / `[取回:2]`）的准确屏幕矩形并验证 hover 变红，再点击并同时观察客户端 `NPCLegacy button` 日志与服务端 `S.NPCStorage`；两处都出现后才继续翻页。在此之前保持未验状态。

## 复测（第二轮，仍未取得 F1001）

独立临时环境重跑后，定位到两条使上一轮点击失效的界面事实，均为源码可证：

| 事实 | 源码位置 | 影响 |
|---|---|---|
| 经典选角页「开始游戏」只在**点选角色槽之后**启用 | `ApplyLegacySlotSelection()`：`_skinStart.Enabled = has`，未选中槽为 -1 | 直接点开始按钮无任何反应，也不会发 `SendStartGame`；必须先点角色槽 |
| 预游戏画布是 **640×480 等比缩放**到窗口 | `UiScaler.PregameScale/ PregameTransform`：`min(h/480, w/640)`，800×600 下 scale=1.25、offset=0 | 建角页按钮必须按 1.25 换算；退出钮画布 `(491,444)` 对应屏幕 `(631,573)` |

按这两条修正后，「开始游戏」成功发出 `SendStartGame` 并进入世界（`[Game] 进入游戏!`），说明整条登录/选角链路正常。

但 NPC 交互仍未能稳定复现：把角色置于 #24 旁 `(395,116)` 后，按屏幕差分挑出的候选点（如 `(370,260)`）点击未打开对话，多次尝试均未产生新的 `[NPCLegacy] button` 或 `NPCCall`。也就是说，本轮**连 NPC 菜单都没重新打开**，比上一轮更早失败，问题出在“点中 NPC 精灵”这一层，而不是链接锚点或服务端。

未做任何伪造包、GM 页面注入或数据库改写；失败点如实记录。

## 结论（修订）

两轮都未取得 F1001，但失败层次不同：第一轮打开了 NPC 菜单、只在链接锚点上失手；第二轮连 NPC 对话都没打开。因此下一轮应先用可验证的定位手段解决“点中 NPC”（例如用 `NPCCall` 之外的可行方式确认目标精灵的屏幕矩形，或直接以 `--npc-func-audit --npc-func-audit-only storage` 走仓库自带的 `ClickNpcAsync` + `ClickNpcLink` 确定性路径），再验证 `S.NPCStorage` 与 F1001，最后才谈翻页。在此之前仓库分页保持未验。
