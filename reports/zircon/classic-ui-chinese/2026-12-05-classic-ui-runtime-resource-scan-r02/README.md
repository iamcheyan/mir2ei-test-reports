# 经典 PC UI 运行时图库复核：纠正与结论 r02

日期：2026-12-05  
源码：`fix/npc-dialog-layout-20261202`，提交 `92d16d582a0d1f5a80c80b638d506981b1a30a83`

## 结论

**当前经典 PC UI 已知可达固定标签无新增未覆盖韩文。** r01 对 `Data/GameInter.Zl` 的扫描是现代 ZL 库统计；经典模式的 `MirSkin` 会先尝试 `LegacyEI/Data/*.wil/.wix`。因此 r01 的整库帧数/OCR 总数不能直接代表经典运行时可见内容，F160/F250/F280 的同索引帧结论也需按实际 WIL 来源修正。

本次检查覆盖当前 PC UI 使用的 WIL、ZL 回退和注册物品图标库，并按当前控件引用、透明度、中文遮罩和 System.db 数据引用分类候选。原始资源内确实存在韩文图案，但可达内容已由中文控件替换、完全透明，或无当前代码/数据入口。**没有发现需要新增本地化代码的可达固定标签。** 普通出售闭环仍按既有报告记为 **BLOCKED**，与本图库复核分开。

## 经典运行时资源解析

`MirSkin.GetTexture` 在 `LegacyUi` 模式先尝试 `LegacyWilLibrary`；索引在 WIL 范围内且返回纹理时用 WIL。若 WIL 索引超界或返回空，代码会继续尝试 ZL。故 ZL 可能用于 WIL 帧数之外的索引，也可能用于空 WIL 索引；两类回退均计入本次筛查。`StoreItem` 不属于 `IsUiLibrary`，由物品格直接从 `Data` 读取 ZL；大小写不敏感的 `ResolvePath` 将 `StoreItem.Zl` 解析为现有的 `Storeitem.Zl`。

WIL 帧数由客户端 `LegacyWilLibrary` 解码，并用 Mir3-Research `wilsdk.py` 独立检查 WIX 偏移和 WIL 帧头；总帧数与有效帧数一致。ZL 由客户端 `ZlLibrary` 在 headless Godot 中解码。临时扫描器构建成功（0 warnings、0 errors）；未修改生产代码或数据库。Tesseract 5.5.3 `-l kor` PSM 3 为主筛选；仅 `GameInter.wil` 另做 PSM 6 高灵敏度补查。
OCR 命中只作为候选，另按原图、控件引用、透明度、中文遮罩和实屏证据分类。

| WIL 库 | WIL 帧数 / 有效帧 | ZL 帧数 / 有效帧 | ZL 高于 WIL 范围的有效帧 | 空 WIL 索引处的 ZL 有效帧 |
|---|---:|---:|---:|---:|
| `GameInter` | 1,103 / 253 | 9,450 / 2,485 | 2,060 | 281 |
| `Interface1c` | 2,000 / 1,027 | 3,020 / 1,488 | 334 | 463 |
| `ProgUse` | 560 / 76 | 1,600 / 392 | 203 | 117 |
| `inventory` | 1,440 / 499 | 8,153 / 2,365 | 1,483 | 383 |
| `NPCface` | 440 / 46 | 941 / 93 | 35 | 50 |

无对应 WIL、直接从 ZL 读取的其他图库：`Interface` 311/282、`Interface1c-Extended` 3/3、`GameInter2` 3,700/763、`MIcon` 1,773/224、`Background` 100/6、`MiniMap` 289/185、`MiniMapIcon` 138/138、`CBIcons` 350/199、`QuestIcons` 90/90、`MiniGames` 113/113、`Flag` 1,200/120、`Storeitem` 8,590/2,370（帧数/有效帧）。

## OCR 候选与源码引用

PSM 3 候选帧数：WIL `GameInter` 3、`Interface1c` 10、`ProgUse` 1、`inventory` 10、`NPCface` 1；ZL-only `Interface` 4、`GameInter2` 25、`MIcon` 1、`MiniMap` 3、`CBIcons` 1、`QuestIcons` 1、`Storeitem` 34，其余为 0。WIL 对应 ZL 高索引/空帧回退另行筛查：`GameInter` 57/0、`Interface1c` 7/7、`ProgUse` 2/9、`inventory` 33/5、`NPCface` 1/0（高索引/空 WIL 命中帧数）。这些均为候选数，不等于可见标签数。

`GameInter.wil` 的 PSM 6 补查共 86 个候选，明显增加小图标和纹理噪声；当前 UI 引用的可读帧在下表逐项分类。`Storeitem.Zl` 34 个低密度候选和 `Inventory.Zl` 的图标候选均经接触表复核；没有可读的新增物品标签。

| 资源帧 | 原图内容 | 当前运行时与代码判定 |
|---|---|---|
| `GameInter.wil` F160 | 小关闭 ✕ 图标 | 经典模式使用 WIL F160。`Data/GameInter.Zl` 同索引是团队信息面板；r01 把两种资源混为一谈。 |
| `GameInter.wil` F250、F280 | F250 背包底图；F280 金属链式滚动轨道 | 两张实际 WIL 帧均无可读 Hangul。r01 的 `자세히보기` / 排行表头来自 ZL 同索引图，不能据此推断经典实屏缺陷。 |
| `GameInter.wil` F263–275 | 修理/变卖/储存模式的韩文烘焙字美术；F264 可读 `수리` | `InventoryDialog.ApplyLegacyModeArt()` 将 `_legacyModeArt.Index=-1`、`Visible=false`；模式操作钮改画中文 `修理`/`出售`/`储存`。普通出售实屏为中文。 |
| `GameInter.wil` F603、F704 | F603 是询问解除名牌的韩文提示；F704 有韩文片段 | 当前 GodotClient 无 F603/F704 控件引用；不可达。 |
| `GameInter.wil` F615、F619 | 行会按下态纹理含 Hangul | `GuildDialog` 使用这两帧作为按下态；`LegacyUiFrame` 局部遮罩并绘制中文“盟主转让”/“行会公告”。既有 F615/F619 实屏截图显示中文“行会”，无可见 Hangul。 |
| `GameInter.wil` F600/F602/F700/F750/F800/F850/F900 | 活动行会、通知、任务、设置、退出、坐骑与组队底图含旧版文字 | `LegacyUiFrame` 对可见标签做中文替换；[49 个实例与对应实屏证据](https://github.com/iamcheyan/Zircon-Godot/blob/92d16d582a0d1f5a80c80b638d506981b1a30a83/docs/PC_CLASSIC_CHINESE_UI_COVERAGE.md)已覆盖。 |
| `GameInter.wil` F921 | WIL 按下态帧 | `GroupDialog.PressedIndex=921`，但控件 `Modulate` alpha=0，完全透明。 |
| `GameInter.Zl` F358/F385/F831 | 垃圾桶、NPC 滚动箭头、寄售筛选按钮图标 | 对应 WIL 帧为空，当前控件从 ZL 回退绘制；三帧均无可读 Hangul。 |
| `GameInter.wil` F1050 | 交易背景嵌入 `교환` | `LegacyUiFrame` 遮罩并绘制中文“确认交易”；[已有普通双人交易实屏](../2026-12-04-trade-empty-state-localization-r01/screenshots/TRADE-empty-dialog-TradeOne-800x600.svg)显示中文且无 `교환`。 |
| `Interface1c.Zl` F5、F102 | F5 年龄警告；F102“캐릭터생성”标题 | WIL 对应索引为空，但当前登录页只引用 WIL F0–F2，选角/建角按钮使用 WIL F50–F98；无 F5/F102 当前代码引用。 |
| `GameInter2.Zl` F2000 | 捐赠进度面板（`기부 현황`、`목표량`） | 当前代码无 F2000 或该面板的资源索引引用；不可达。 |
| `Inventory.Zl` F5250 | 小型物品图标，OCR/视觉候选可能含 `흑룡` | 当前 System.db 500 个 ItemInfo 中无 `Image=5250`；CurrencyInfoImage 中也无 `Image=5250`；源码无静态 5250 引用。当前数据没有此物品图。 |
| `Inventory.Zl` F972–976 | 单字 OCR 命中 | 接触表复核为图标噪声，无可读标签。 |
| `GameInter.Zl` 高索引 F5700 | NPCSocket 面板图 | 当前唯一面板调用点是 `NPCSocketDialog`；该数据版本无对应 NPC socket 服务入口。图像复核未发现可读文字。 |
## 图像与实屏证据

| 证据 | 审核结果 |
|---|---|
| [WIL F160 关闭图标](screenshots/GAMEINTER-WIL-F160-close-icon.png) / [ZL F160 团队面板](screenshots/GAMEINTER-ZL-F160-group-info-not-runtime.png) | 两份同编号帧内容不同；经典运行时使用 WIL 小 ✕。 |
| [WIL F250](screenshots/GAMEINTER-WIL-F250-inventory-background.png) / [WIL F280](screenshots/GAMEINTER-WIL-F280-scroll-track.png) | 实际 WIL 源帧无可读 Hangul。 |
| [WIL F264 模式字](screenshots/GAMEINTER-WIL-F264-mode-art-not-drawn.png) | 原始 WIL 有 `수리`；InventoryDialog 不绘制该字图，改用中文模式控件。 |
| [WIL F603 提示](screenshots/GAMEINTER-WIL-F603-unreferenced-prompt.png) / [WIL F1050 交易底图](screenshots/GAMEINTER-WIL-F1050-trade-background.png) | F603 无引用；F1050 的 `교환` 由中文替换层覆盖。 |
| [Interface1c F5](screenshots/INTERFACE1C-ZL-F5-age-warning-unreferenced.png) / [F102](screenshots/INTERFACE1C-ZL-F102-character-creation-unreferenced.png) / [GameInter2 F2000](screenshots/GAMEINTER2-ZL-F2000-donation-unreferenced.png) | 原始资源图；当前代码无对应控件引用。 |
| [Inventory F5250](screenshots/INVENTORY-ZL-F5250-unreferenced-item-icon.png) / [F972–976](screenshots/INVENTORY-ZL-F972-976-fallback-icons.png) | F5250 无当前定义数据引用；F972–976 为无字图标。 |
| [StoreItem OCR 候选接触表](screenshots/STOREITEM-ZL-ocr-candidate-contact-sheet.png) / [GameInter 空 WIL 回退图标](screenshots/GAMEINTER-ZL-active-blank-WIL-icons.png) | StoreItem 候选无可读 Hangul；F358/F385/F831 为图标/按钮，不含可读文字。 |
| [行会 F615 按下态](https://github.com/iamcheyan/Zircon-Godot/blob/92d16d582a0d1f5a80c80b638d506981b1a30a83/screenshots/pc-classic-chinese-ui/GUILD-F600-pressed-003-800x600.png) / [F619 按下态](https://github.com/iamcheyan/Zircon-Godot/blob/92d16d582a0d1f5a80c80b638d506981b1a30a83/screenshots/pc-classic-chinese-ui/GUILD-F600-pressed-005-800x600.png) | 中文行会文本可读，无可见 Hangul。 |
| [双人交易空窗](../2026-12-04-trade-empty-state-localization-r01/screenshots/TRADE-empty-dialog-TradeOne-800x600.svg) | 实屏显示中文“确认交易”，无 `교환`。 |
| [NPC #19 普通出售页](../../npc-shops/2026-12-05-ordinary-sale-r04/screenshots/NPC19-armor-sell-panel-800x600.png) | 实屏“变卖/卖出”等中文可读，无 Korean mode art。 |


## 台账修正与范围

- r01 的 `9450/2485/392/29` 是现代 GameInter.Zl 全库扫描数，不是经典 WIL 运行时的命中总数；F160/F250/F280 的旧资源解释由本报告更正。
- 经典模式已登记 UI 库中，没有新的可达固定 Hangul；当前 49 个实例仍为 42 个覆盖、7 个移除，已知活动项未覆盖数仍为 0。
- 本次扫描覆盖当前注册/实际用于 PC UI 的图库和回退，包括 StoreItem。未注册的 `SaleItem`/`Storeitems`、怪物、地图地面和角色外观等非 UI 库不计入本次范围。
- 全窗口尺寸矩阵及数据中不存在的服务页仍按覆盖台账中的既有后续/阻塞项管理。

## 计划与源码

计划：[classic-ui-runtime-resource-scan.md](../../../../plans/zircon/classic-ui-runtime-resource-scan.md)，计划提交 `d66d3834b152f08ec515c4e2235f185655106bec`。源码解析：[MirSkin.cs](https://github.com/iamcheyan/Zircon-Godot/blob/92d16d582a0d1f5a80c80b638d506981b1a30a83/GodotClient/Controls/MirSkin.cs)、[LegacyUiFrame.cs](https://github.com/iamcheyan/Zircon-Godot/blob/92d16d582a0d1f5a80c80b638d506981b1a30a83/GodotClient/Controls/LegacyUiFrame.cs)、[InventoryDialog.cs](https://github.com/iamcheyan/Zircon-Godot/blob/92d16d582a0d1f5a80c80b638d506981b1a30a83/GodotClient/Controls/InventoryDialog.cs)。
