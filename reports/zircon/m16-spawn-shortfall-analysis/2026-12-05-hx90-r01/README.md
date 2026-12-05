# Zircon M16：9 条离线刷怪配额不足根因复核

- **审计日期：** 2026-12-04（JST）
- **扫描源码基线 SHA：** `1e114175fc5c5d6e5da5034bdeb5895859717fcd`
- **扫描摘要：** 日志记录 282 张地图、2,156 条规则，`rulesWithShortfall=9`；CSV 复筛 `record_type=rule AND actual_count < expected_count` 得到 9 行。
- **范围：** 只分析既有 `--require-full` 离线扫描证据。没有启动服务/客户端、运行测试/构建或读取运行中的数据库。

## 判读口径

- `actual/expected` 对应 CSV 的 `actual_count/expected_count`；九行中 `alive_count` 与 `actual_count` 相同，`unfilled = expected - actual`。
- `eligible_cells` 在九行均为空。测试代码为普通 rule 行写 CSV 时直接输出空字符串（`Program.cs:169-180`）；只有 Bichon map summary 才写入有效可走格计数（`Program.cs:201-223`）。因此此字段在本表是**不适用/未采集**，不能据空值推断区域没有格子。
- 桶编号使用 CSV 中 8×4 网格的零起始索引，按行优先排列；下表只列非零桶，完整桶数列可由 CSV 的 32 个 `bucket_counts` 值复核。
- `safezone/portal` 列依次为 `safezone_hits / redzone_hits / portal_hits`；九行均为 `0/0/0`。`duplicate_cells` 九行均为 0；两次补足分别均为 0。
- 分类只表达现有证据支持的方向，不等同于已证明根因。置信度是对该分类的置信程度。

## 九条规则

| # | 地图 / 区域 / 类型 | 怪物 | 配额 → 实际（短缺） | reason；distributed | eligible_cells；占用桶 / 非零 bucket_counts | safezone / portal；重复；补足 1/2 | 分类；置信度 | 证据与下一项验证 |
|---|---|---|---:|---|---|---|---|---|
| 1 | D604 Banya Stone Cave Lv 4 / Whole Map / None | Bone Archer | 125 → 44（81） | `ordinary_area`; true | 空；10/32：1:2, 2:6, 3:4, 8:3, 9:7, 10:8, 11:4, 12:1, 17:4, 18:5 | 0/0/0；0；0/0 | 容量/布局证据支持；中 | 与同图 Bone Bladesman 同时大幅未满，且生成仅落在 10 个空间桶；无安全区、传送缓冲命中或重复坐标。D604 资源文件为 36,903 bytes，但字节数不能证明可落点容量。下一步在相同地图/区域规则下计数有效候选格与实际可放置格，再比较总配额。 |
| 2 | D604 Banya Stone Cave Lv 4 / Whole Map / None | Bone Bladesman | 300 → 107（193） | `ordinary_area`; true | 空；10/32：1:5, 2:23, 3:4, 8:7, 9:11, 10:23, 11:12, 12:4, 17:5, 18:13 | 0/0/0；0；0/0 | 容量/布局证据支持；中 | 与第 1 行共享相同的桶集合；扫描中 D604 两条普通怪规则合计只生成 151/425。它支持共同布局/候选格受限的方向，但没有候选格总数，不能证明 151 是地图容量上限。建议同第 1 行。 |
| 3 | D605 Banya Stone Cave Lv 5 / Whole Map / None | Arch Lich Taedu | 1 → 0（1） | `boss`; false | 空；0/32：无非零桶 | 0/0/0；0；0/0 | 可能为机制限制；低 | 单只首领完全未出现，且该规则被分布策略排除（`reason=boss`）。排除分布只解释 `distributed=false`，不能单独解释 `DoSpawn` 未生成；CSV 也没有该首领的 spawn 失败原因。先核对首领规则/刷新时序与区域点集，再在受控离线副本或获批实机窗口观察一次完整刷新周期。 |
| 4 | D605 Banya Stone Cave Lv 5 / Whole Map / None | Bone Archer | 150 → 49（101） | `ordinary_area`; true | 空；4/32：0:29, 8:8, 16:7, 24:5 | 0/0/0；0；0/0 | 容量/布局证据支持；中 | 同图 Bone Bladesman 也仅生成 131/400；两条规则落在同一条桶列（0、8、16、24），空间分布集中且无重复/安全区/传送命中。地图资源 36,903 bytes 本身不足以量化可放置格。建议按候选格复测共同容量，并检查区域点集是否只覆盖一窄列。 |
| 5 | D605 Banya Stone Cave Lv 5 / Whole Map / None | Bone Bladesman | 400 → 131（269） | `ordinary_area`; true | 空；4/32：0:76, 8:29, 16:17, 24:9 | 0/0/0；0；0/0 | 容量/布局证据支持；中 | 与第 4 行占用桶完全一致；D605 两条普通怪规则合计 180/550。分布形态支持区域范围狭窄或可落点有限，但缺少区域候选格总数和堵塞/可达性量测，暂不能把配额判为必然不可实现。建议同第 4 行。 |
| 6 | D8102 北部蚂蚁洞穴1层1 / Ant Commander Spawn / Spawn | Ant Commander | 90 → 0（90） | `boss`; false | 空；0/32：无非零桶 | 0/0/0；0；0/0 | 区域/配置可疑；中 | 四张北部/东部蚂蚁洞地图上的同名 Spawn 区域规则均为 90 → 0，具重复模式；区域类型不是普通 Area。可能是该 Spawn 区域没有可用 PointList，或规则/怪物机制不适配此区域；CSV 未输出 PointList 长度，无法定因。检查该规则的 BitRegion/PointRegion、生成点映射到有效格的数量及怪物首领属性。 |
| 7 | D8104 北部蚂蚁洞穴1层3 / Ant Commander Spawn / Spawn | Ant Commander | 90 → 0（90） | `boss`; false | 空；0/32：无非零桶 | 0/0/0；0；0/0 | 区域/配置可疑；中 | 与 D8102 同怪、同区域名、同配额且同为零生成。D8104.map 存在（590,028 bytes）；文件存在并不能证明该区域包含可用生成点。与第 6 行一起核对四图区域几何和规则关联。 |
| 8 | D8202 东部蚂蚁洞穴1层1 / Ant Commander Spawn / Spawn | Ant Commander | 90 → 0（90） | `boss`; false | 空；0/32：无非零桶 | 0/0/0；0；0/0 | 区域/配置可疑；中 | 与另外三条 Ant Commander Spawn 规则完全相同的零生成模式；D8202.map 存在（590,028 bytes），但 CSV 没有候选格测量。建议按第 6 行验证区域点集、有效格及规则索引。 |
| 9 | D8204 东部蚂蚁洞穴1层3 / Ant Commander Spawn / Spawn | Ant Commander | 90 → 0（90） | `boss`; false | 空；0/32：无非零桶 | 0/0/0；0；0/0 | 区域/配置可疑；中 | 与 D8202、D8102、D8104 构成四图重复规则；D8204.map 存在（590,028 bytes）。共性优先指向区域定义/规则配置或首领刷怪机制，而非已证实的地图容量。建议四图并行对照 PointRegion/BitRegion 和同类可成功 Spawn 区域。 |

## 实现与字段证据

- 扫描对每图按文件名生成固定随机种子，加载地图、为所有区域调用 `CreatePoints`、执行地图 setup、应用安全区并创建 movement（`Program.cs:81-93`）。每条规则记录 `distributed`、排除原因和有效期望值；仅当前地图 respawn index 且非 event 的规则纳入期望值（`Program.cs:103-117`）。地下城普通怪按 multiplier 调整，首领不乘倍率（`Program.cs:367-372`）。
- `ExclusionReason` 将 boss、announce、event、非零 respawn index、时间窗、特殊 AI、城堡/链接标记、任务区域和 movement-linked 规则作为分布策略排除原因（`Program.cs:374-388`）。CSV 的 `reason=boss` 说明被排除于分布策略；本身不证明服务器会禁止首领刷新。
- 扫描保留已生成对象，每个模拟调度 tick 对未满规则最多再调用一次 `DoSpawn`，总共两轮（`Program.cs:119-133`）；最终 `unfilled=max(0,effectiveExpected-actual)`，并统计桶、safezone、redzone、portal buffer 与重复坐标（`Program.cs:135-167`）。因此 `refill_1_added=0/refill_2_added=0` 是这两次离线调用没有新增对象，不是无限期刷新周期结论。
- `portal_hits` 按 spawn 点是否落在传送 region 的 3 格缓冲集合计算（`Program.cs:340-362`）；分布生成还会因落在 movement/portal 原格而触发不变量失败（`Program.cs:142-163`）。九行的 portal hit 都为 0，未见 portal buffer 解释。
- 代码快照的 CSV writer 对 rule 行将 `eligible_cells` 固定写为空字符串（`Program.cs:169-180`）。因此它不表示字段漏测；rule 行确实未测区域合格格数。只有 Bichon 专用 map summary 计算 `map.ValidCells` 中非安全区且不在 portal buffer 的格数（`Program.cs:201-223`），不能借用该值解释这六张地图。
- 区域类型枚举中 `Spawn=3`、`Area=1`（`LibraryCore/Enum.cs:389-399`）；`MapRegion.CreatePoints` 仅从 `BitRegion` 或 `PointRegion` 构造点集（`LibraryCore/SystemModels/MapRegion.cs:144-185`）。生成位置通过从 Region.PointList 随机抽样，最多尝试 20 次（`ServerLibrary/Models/MapObject.cs:789-803`）。该实现可用于解释“Spawn 区域点集为空”这一待验证假设；它不是本 CSV 已提供的事实。
- **源码对齐限制：** 扫描日志记录 `UsesDistributedPlacement=available`，测试快照通过反射探测该属性（`Program.cs:69-72`）。当前读取到的补充 `ServerLibrary/Models/Map.cs` 中 `SpawnInfo` 定义/`DoSpawn`（`411-509`）没有该属性或分布实现。无法仅凭给定 SHA 文件和当前工作树证明两者完全对应，因此本报告将这部分服务端实现引用视为机制背景，不用来断言扫描构建的确切落点算法。应以扫描构建对应提交源码复核该属性及其实际候选格筛选逻辑。

## 地图资源交叉检查与限制

- 指定资源目录中六个文件均存在。D604/D605 各 36,903 bytes；D8102/D8104/D8202/D8204 各 590,028 bytes。文件识别为二进制 data；本次没有可靠的地图格式解码/可走格解析依据。文件字节数不能转换成地图宽高、可达格数或刷怪容量。
- 资源文件检查只能确认文件存在与大小；无法从中确认区域边界、阻挡、墙内格、portal buffer 覆盖范围或生成候选点数量。D604/D605 的桶集中度来自本次 CSV 实际落点，能支持布局受限方向，但不是可用格容量测量。
- 扫描日志是合成离线执行，固定 `SEnvir.Now` 到 2026-11-26 23:59:59 UTC、固定随机种子，并在临时复制的 System.db 上初始化（测试快照 `Program.cs:44-58, 83-84`）。日志最终显示 2,156 条规则中 9 条短缺。此结果不证明线上运行状态、玩家可达性、完整刷新时序或首领实际行为。
- 本次未读取 `System.db` / `Users.db`；规则的 PointRegion/BitRegion、`RespawnInfo.Count` 原始配置、怪物 IsBoss/特殊 AI 数据未在 CSV 完整导出。也没有实机截图或运行时刷新观测。

## 优先级与下一步

1. **优先查四条 Ant Commander Spawn 区域规则。** 四张地图配置形态一致、90 只均为零、无任何占用桶；先比对区域点集是否为空/越界，以及其中 `map.GetCell(point)` 有效的点数。再确认 Ant Commander 首领标记、RespawnIndex、区域规则与分布排除策略是否符合设计。若点集非空，记录每次尝试失败原因及是否有 AliveCount 变化。
2. **其次量测 D604/D605 的共同可放置容量。** 对照每图两条普通怪规则的 Region.PointList 与有效 Cell，统计候选点总数、去重数、安全区/portal buffer 排除数、已占格和可放置余量；再比较目标配额合计 425/550。若候选点远多于配额，转查区域点集过滤/重试实现或对应分布策略，不直接减配额。
3. **单独复核 D605 Arch Lich Taedu 首领。** 检查当前地图 respawn index、首领 rule region 的点集、延迟/时间窗和实际完整周期；单次离线 0/1 不能证明线上缺失。
4. **实机复测按 M16 T-03 的边界执行。** M16 要求在经典地图抽查刷怪密度、不可站墙体内刷怪和怪物呈现（M16 文件 `57-64`），并明确最终需要实机样本；先完成离线配置/候选格对照，再安排有运行许可的玩家窗口验证，不以本次扫描替代实机结论。

## 结论

九条中，四条 D604/D605 普通怪短缺有桶集中和同图多规则共同短缺证据，暂归为**容量/布局证据支持**，但容量上限尚未量出；四条 Ant Commander Spawn 规则优先归为**区域/配置可疑**；D605 单只首领归为**可能为机制限制**，仍需核对首领机制与刷新条件。现有证据不足以把任一条定性为代码缺陷，也不足以推断线上必然复现。