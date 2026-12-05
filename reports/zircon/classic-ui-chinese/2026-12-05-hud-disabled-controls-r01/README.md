# 经典 PC HUD disabled 入口实屏复测 r01

## 结论

**PASS（本轮限定入口）**：普通账号在经典 800×600 HUD 中点击 CashShop 按钮后只打开角色窗；按 `Y`（GameStoreWindow）和 `U`（CompanionWindow）没有打开商店或伙伴窗。未发生购买、交易、邮件或外部请求。

## 环境与账号

- 源码：临时 worktree `ce8f392e1e`（`Shift+Tab` 拾取键位修复）；ServerCore 输出与 `Users.db` 均在 `/tmp/zircon-sale9.m0CZ2J`。
- 服务端只监听 `127.0.0.1:27109` 与 `127.0.0.1:27110`；进程 cwd 为临时 `server/app`，`System.db` 为只读副本。
- GUI 普通账号角色 `Sale9Probe`，`Admin=False`。报告和截图不含账号邮箱或密码。
- 未点击 ExchangeButton：LegacyHud 回调会发送 `C.TradeRequest`。DungeonFinderWindow 没有默认按键入口，本轮未触发。

## 操作与实屏结果

1. 登录并进入 Bichon Town；基线 HUD 见 `HUD-disabled-baseline-zh-800x600.png`。
2. 点击 legacy CashShop 按钮（MainPanel 位置 `(665,16)`，屏幕约 `(685,500)`）。`GameScene` 的 legacy 回调实际调用 `ToggleCharacterWindow()`；CharacterDialog 打开，没有 GameStore 或购买面板。见 `HUD-disabled-cashshop-opens-character-800x600.png`。
3. 按 `Y`（`KeyBindAction.GameStoreWindow`）：没有打开 GameStore 或购买窗口。见 `HUD-disabled-gamestore-key-noop-800x600.png`。
4. 按 `U`（`KeyBindAction.CompanionWindow`）：没有打开 Companion 窗口。见 `HUD-disabled-companion-key-noop-800x600.png`。

## 隔离库复核

停服后 MirDB 审计，前后均为 1 account、1 character、3 `UserItem`、5 `UserCurrency`、0 `MailInfo`，Gold `0`；初始物品及 `Bound/Worthless` 标记一致。`CurrentLocation` 从 fixture `(456,400)` 变为 `(447,350)`，账号、物品、货币和邮件数据没有变化。

构建检查：`dotnet build GodotClient/ZirconClient.csproj -c Debug`，0 errors、6 warnings。

## 范围

本报告覆盖 CashShop legacy 回调与 Y/U disabled 快捷键，不代表普通物品出售闭环已通过；该闭环仍按 sale r05 报告标记 BLOCKED。
