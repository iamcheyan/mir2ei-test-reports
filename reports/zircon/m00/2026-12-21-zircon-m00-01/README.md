# zircon-accept-m00-01：只读核对四处 System.db 哈希与来源

- 日期：2026-12-21，JST（UTC+09:00）
- 状态：**PASS**
- 范围：仅验证 M00 的“只读核对四处 System.db 哈希与来源”原子点。
- 源码版本：隔离源码 worktree `88c95f58872c4064e630c41fc12b2051925fe6f3`；worktree 状态干净。
- 平台/UI：HX90/Linux；本原子点为只读审计，未启动客户端或服务端。
- 数据类型：只读 `System.db` 文件元数据与 SHA-256；未复制、修改或打开数据库内容。

## 前置与 readiness

已先读取仓库 `AGENTS.md`、`/workspace/zircon/goal-list/00-总则.md` 和 M00 模块卡，并调用固化入口 `scripts/zircon-readiness.sh`。

readiness 结果：`verdict=ready`。

- HOLD：未发现暂停标记。
- AUTH：当前工作机授权文件存在且可读，内容未输出。
- SOURCE：隔离源码基线目录可读。
- DB：四处 `System.db` 均存在且可读。
- LOOPBACK：已配置隔离 loopback 端口 `127.0.0.1:17000`；本原子点未启动服务。

## 操作、预期与实际

| 用例 | 操作 | 预期 | 实际 | 状态 |
|---|---|---|---|---|
| M00-T01 | 对四处 `System.db` 执行只读 SHA-256 核对，并记录来源与文件元数据 | 四处源文件内容完全一致 | 四处 SHA-256 均为 `511595c3f5709d21f6d771641ce3b5730a556da2e0b1cccfe05ca07b26dda865`，大小均为 3,404,603 字节；内容一致 | **PASS** |

## 哈希与来源证据

| 来源 | SHA-256 | 大小 |
|---|---|---:|
| 隔离源码基线的 `System.db` | `511595c3f5709d21f6d771641ce3b5730a556da2e0b1cccfe05ca07b26dda865` | 3,404,603 |
| Zircon 仓库根的 `System.db` | `511595c3f5709d21f6d771641ce3b5730a556da2e0b1cccfe05ca07b26dda865` | 3,404,603 |
| mir2ei Database 的 `System.db` | `511595c3f5709d21f6d771641ce3b5730a556da2e0b1cccfe05ca07b26dda865` | 3,404,603 |
| mir2ei Data 的 `System.db` | `511595c3f5709d21f6d771641ce3b5730a556da2e0b1cccfe05ca07b26dda865` | 3,404,603 |

## 真实动作与证据

- 操作前状态：readiness 通过；四处文件均可读；隔离源码 worktree 为干净状态。
- 真实动作：使用 `sha256sum` 和只读 `stat` 核对四处文件；未写入数据库，未启动测试进程。
- 操作后真值：四处文件 SHA-256 和大小一致；未产生客户端/服务端日志或截图，因为本原子点不包含 UI 或运行态操作。
- 脱敏证据：本报告仅保留来源类别、SHA-256 和文件大小；未记录凭据、Token、内部连接信息、原始日志或数据库内容。

## 结论

四处 `System.db` 的只读哈希与来源核对通过，满足本原子点的验收标准。按任务范围到此停止，不执行 M00 其他用例。
