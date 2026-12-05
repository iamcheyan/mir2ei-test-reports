# GameInter 韩文资源全量扫描：实机可达性结论 r01

> **更正（2026-12-05，见 r02）**：本报告扫描的是现代 `Data/GameInter.Zl`，不是经典模式的首选 EI WIL/WIX 来源。经典 `MirSkin.GetTexture` 对有效 WIL 帧优先使用 `LegacyEI/Data/GameInter.wil/.wix`，只有 WIL 缺失、空帧或索引超界时才会继续尝试 ZL。因此本报告的 9450/2485/392/29 统计和 F160/F250/F280 资源外观不能单独作为经典运行时结论；请以[运行时资源复核 r02](../2026-12-05-classic-ui-runtime-resource-scan-r02/README.md)为准。本报告的既有实屏截图只证明截图中实际显示的页面。

日期：2026-12-05  
结果：**PASS（可达界面无韩文）；同时补充 2 条确切资源事实**  
源码：`fix/npc-dialog-layout-20261202`，`485694db002173584e3397979c9c6b94dba8ed8f`

## 目的

台账长期写着“其它 UI 帧尚未全量扫描”“不能声称发现总数已封闭”。本报告把 `GameInter.Zl` 扫完，并把命中帧逐帧判定**是否可达**——只有可达才构成可见可读性缺陷。

## 扫描方法与结果

用客户端自带 `ZlLibrary`（`GodotClient/Formats/ZlReader.cs`）解码整个 `GameInter.Zl`，逐帧导出 BMP，再用 `tesseract -l kor` OCR，统计 Hangul 字符数。

| 项 | 数值 |
|---|---|
| 总帧数 | 9450 |
| 有像素帧 | 2485 |
| OCR 含 Hangul 的帧 | **392** |
| 其中 Hangul ≥3 字符 | 29 |

## 关键判定：命中帧的可达性

逐帧核对客户端代码引用（`Index = <n>` 且 `LibraryFile.GameInter`）：

- **不可达**（零引用，不计可见缺陷）：`F486「게임 종료」`、`F491「도움말」`、`F1736「빗맞음」`、`F1737「막마냄」`、`F1741「수련대성공!」`、`F1952「오우제톡」` 等。
- **可达但被几何排除**：`F250` 与 `F280`。

## F250 / F280：确实内嵌韩文，但当前不可见

- `F250`（背包主背景，284×394）顶部内嵌 `자세히보기`（“查看详情”），实测位于原帧 `x≈110–181, y≈15–29`。
- `F280`（整合式竖向滑轨）内嵌 `순위 전투력 캐릭터명 등락`（排行表头）。

但 `InventoryDialog.ApplyLegacyEiLayout()` 把 F250 贴在窗口内 `(-114, -94)`，因此该行映射到窗口 `y ≈ -79…-65`——**完全落在窗口上方可见区之外**。实机确认背包顶部只有中文 `[包裹] 负重 11 / 总量 51`，无韩文。

`F280` 在 `_legacyScrollClip`（窗口内 `x=248, y=40, 16×216`）中被裁剪，表头同样不可见。

## 证据

- [F250 内嵌韩文 자세히보기](screenshots/F250-embedded-hangul-jasehi-bogi.png)
- [F280 内嵌韩文排行表头](screenshots/F280-embedded-hangul-ranking.png)
- [实机背包顶部：中文、无韩文](screenshots/INV-top-strip-zh-800x600.png)

## 结论

- 可达界面**未见韩文**；命中帧要么零引用、要么被窗口几何排除。
- 但“总数已封闭”仍不能宣称：低密度命中的 392−29 帧多为 OCR 噪点但未逐帧判定，且其它图库（`Interface.Zl`、`Interface1c.Zl` 等）本轮未扫。
- 遗留风险已具名：若将来调整 `InventoryDialog` 的 `_background.Location` 或滚动条裁剪框，`F250`/`F280` 的内嵌韩文可能重新进入可见区。

## 补充：台账候选帧的当前源码引用核对

对台账列出的 F344/F345/F277/F471/F651/F801/F920/F921/F1002，在当前 GodotClient 中精确检查 `Index`、`HoverIndex`、`PressedIndex`、`DisabledIndex` 赋值及图库配对：

| 候选 | 当前源码证据 | 可见性结论 |
|---|---|---|
| F344、F345、F277、F471、F651、F801 | 未找到对应资源索引赋值或 `LibraryFile.GameInter` 配对。 | 当前 GodotClient 无可达控件引用；数值命中只见布局坐标、尺寸等无关值。 |
| F920 | 无独立帧索引赋值；`GroupDialog.cs` 注释指出其图案已烘焙进 F900，当前背景控件使用 `LibraryFile.GameInter` / `Index=900`。 | F920 不作为独立控件帧绘制；实际可见背景 F900 已纳入已有 GroupDialog 实屏检查。 |
| F921 | `GroupDialog.ApplyLegacyEiLayout()` 将 `PressedIndex=921` 绑定到 `ToggleAllow()`；图库为 `GameInter`，控件 `Modulate` alpha 为 0。 | 代码可达但完全透明；按下态帧不会显示其中像素。 |
| F1002 | `PaperDoll.ResolvePresetEquipmentEffect()` 的装备图片编号映射 `1002 => 1000`；不是 GameInter 帧索引。 | 不构成 F1002 的 UI 资源引用。 |

本补查只判定当前 GodotClient 的直接资源索引引用，不推断其它图库或运行时动态生成帧。剩余未封闭项仍为 363 个低密度 OCR 命中帧（392−29，Hangul 字符数少于 3）以及本轮未扫的其它图库。

