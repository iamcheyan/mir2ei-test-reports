# Zircon 刷怪回归

源码版本 `1e114175fc5c5d6e5da5034bdeb5895859717fcd`。使用 .NET 10，在两个临时目录并行运行。

| 用例 | 操作 | 预期 |
|---|---|---|
| 刷怪分布 | 运行 `SpawnDistributionChecks --synthetic-only` | 合成场景的分布规则断言通过 |
| 刷新生命周期 | 运行 `SpawnLifecycleChecks` | 合成地图的刷新生命周期断言通过 |

记录退出码和断言摘要。实机刷怪与完整地图库验收另有计划。
