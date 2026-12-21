# zircon-accept-m00-01：只读核对四处 System.db 哈希与来源

- 日期：2026-12-21（时区未由环境提供）
- 状态：**BLOCKED**
- 范围：仅验证 M00 的“只读核对四处 System.db 哈希与来源”原子点。
- 源码版本：未进入哈希核对或构建阶段；readiness 仅确认隔离源码基线目录可读。
- 平台/UI：HX90/Linux；未启动客户端，未进入 UI。
- 数据类型：只读环境核验；未打开、复制或修改数据库。

## 前置与 readiness

按要求先读取仓库约定、`00-总则.md` 和 M00 模块卡，并调用固化入口 `scripts/zircon-readiness.sh`。

入口结果为 `verdict=blocked`，具体阻塞项：

- HOLD：`/workspace/zircon-qa-artifacts/goal-longrun/recovery-20261221-1406/HOLD` 存在。
- AUTH：入口未发现当前工作机授权文件。
- System.db：入口检查的四处配置中有两处路径不可读或不存在；本地快速核对显示 `/workspace/zircon/Database/System.db` 和 `/workspace/zircon/Data/System.db` 不存在。
- LOOPBACK：未提供有效的 loopback 端口配置。

## 操作、预期与实际

| 用例 | 操作 | 预期 | 实际 | 状态 |
|---|---|---|---|---|
| M00-T01 | 读取三份约定文件；调用 `scripts/zircon-readiness.sh`；检查 HOLD 和配置路径 | 前置通过后才能只读计算四处 `System.db` 哈希并记录来源 | readiness 判定 blocked。未计算哈希、未复制数据库、未构建源码 | BLOCKED |

## 证据

- readiness 原始摘要保留在本轮执行记录中：`HOLD BLOCKED`、`AUTH BLOCKED`、两项 `DB BLOCKED`、`LOOPBACK BLOCKED`，最终 `verdict=blocked`。
- 未产生截图、客户端日志或服务端日志，因为前置阻塞要求立即停止。
- 未启动服务、客户端或其他测试进程；未访问正式 Users.db/System.db，也未移除 HOLD。

## 结论

无法证明本轮具备无 HOLD、可核验授权、四处源文件可读且 loopback 已配置的执行前提，因此不能安全完成哈希与来源核对，判定 BLOCKED。待授权方清除或正式替换适用 HOLD、补齐当前工作机授权和四处可读路径，并提供有效隔离 loopback 配置后，应另开运行目录重新执行本原子点。
