# 经典 PC UI 运行时图库复核计划 r02

## 目标

校正 `2026-12-05-gameinter-hangul-resource-scan-r01` 的图库范围，并对经典 PC 客户端实际读取的 WIL/WIX 与 ZL 资源重新筛查 Hangul。将每个 OCR 候选与当前 GodotClient 资源索引、窗口几何、文字遮罩及已有实屏证据交叉核对；只把运行中可见的固定文字记作 UI 缺陷。

## 范围与资源来源

经典模式由 `MirSkin` 按库名读取 `LegacyEI/Data/<name>.wil/.wix`；WIL 帧有效时使用 WIL，缺失或无图时可能回退到 `/home/tetsuya/mir2ei/Data/<name>.Zl`。因此必须把对应 WIL 优先帧和 ZL 回退帧分开评估。扫描范围：

- WIL：`GameInter`、`Interface1c`、`ProgUse`、`inventory`、`NPCface`。
- ZL-only UI/图标库：`Interface`、`Interface1c-Extended`、`GameInter2`、`MIcon`、`Background`、`MiniMap`、`MiniMapIcon`、`CBIcons`、`QuestIcons`、`MiniGames`、`Flag`、`StoreItem`。`LibraryList` 把 `StoreItem` 映射到 `StoreItem.Zl`；Linux 下 `MirSkin.ResolvePath` 大小写不敏感地解析现有 `Data/Storeitem.Zl`。`DXItemCell`、NPC 商品页和游戏商店会显示此库的物品图。
- 有对应 WIL 的库同时检查 ZL 中超出 WIL 帧数的索引，以及当前 `MirSkin.GetTexture` 在空 WIL 帧上回退到 ZL 的索引。
- 不扫描未注册到当前 LibraryFile 或不用于 PC UI 的 `SaleItem`/`Storeitems`、怪物、地图地面和角色外观图库。

## 方法与安全范围

- 只读本机资源与当前源码；WIL 用 `LegacyWilLibrary` 在临时 headless Godot runner 中解码，ZL 用客户端 `ZlLibrary` 解码。
- Tesseract 5.5.3 `-l kor` 作为候选筛选；PSM 6 仅用于小型/高密度候选补查。所有可达候选再由图像复核和源码引用/遮罩/裁剪证据分类。
- 使用已有普通账号实屏截图复核已经覆盖的登录、仓库、交易与 NPC 页面；不连接服务器、不写数据库、不执行购买、交易、邮件或外部副作用。
- 临时解码器、OCR 输出和裁剪图仅保存在 `/tmp`，归档只包括脱敏结论及经过审核的证据。

## 验收标准

1. 明确区分经典模式实际 WIL 来源与 modern ZL 回退来源，不再把现代 ZL 同索引的低帧误当作 WIL 实屏帧。
2. 每个可识别 OCR 命中均归类为：当前无引用/数据不可达、被裁剪或透明、被已有中文文字遮罩替换，或当前可见的固定 Hangul。
3. 若发现可见固定 Hangul，修正文案/绘制来源并在真实 PC UI 中验证；否则报告明确列出实屏与源码证据以及剩余 OCR 限制。
4. 更新 PC 经典 UI 覆盖台账，链接到本轮校正报告和提交 SHA。

## 关联

被校正报告：[GameInter 韩文资源全量扫描 r01](https://github.com/iamcheyan/mir2ei-test-reports/blob/zircon-mail-notfound-errors-2026-12-04/reports/zircon/classic-ui-chinese/2026-12-05-gameinter-hangul-resource-scan-r01/README.md)。
