# 测试归档约定

本约定适用于 MIR2EI 相关项目的人工测试、智能体测试、自动化测试与外派任务。所有人使用本仓库作为统一公开索引。每测完一个可独立验收的部分，立即整理报告和证据，提交并推送。即使仍有其他用例未测，也先归档当前部分。失败、阻塞和复测同样保留记录。

## 从计划到交付

1. 开测或派单前，按 [计划模板](templates/plan.md) 写明项目、模块、用例、前置条件、步骤、预期和证据。计划放在 `plans/<项目>/<模块>.md`，并交给执行者。
2. 报告放到 `reports/<项目>/<模块>/<YYYY-MM-DD>-<可读运行名>/README.md`，可公开截图放同一运行目录的 `screenshots/`，例如 `T01-B-whisper-received.png`。同日重复运行加 `-r02` 等后缀。旧轮次保持原结果，新轮次链接前次报告。
3. 报告必须写明日期和时区、测试的客户端/服务端源码提交、平台和模式、测试数据类型、操作步骤、预期、实际和证据。每个用例用 `PASS`、`FAIL`、`BLOCKED`、`SKIPPED` 或 `EXPECTED_REJECT`，并注明理由或下一步。静态检查、自动化和实机证据各自标明。画面必须能对应到用例、步骤和客户端视角。
4. 发布前逐张查看截图并检查将提交的文件。只上传适合公开分享的内容，使用合成测试消息与匿名角色。账号凭据、个人资料、私人聊天、原始日志、数据库和内部连接信息留在本地。需要遮挡时在副本上裁剪或实色覆盖，重新导出后检查画面和元数据，无法公开时在报告里说明证据保留情况。
5. 每个部分独立提交，推送后核对 GitHub 上能打开报告与图。若采用分支或 PR，先推送以留下可回溯记录，再在默认分支合入后更新首页索引。并行任务各自写入独立运行目录，冲突用正常合并处理。交付时返回报告链接和提交 SHA，推送受阻时保留本地提交并记录原因和补推责任。

## 派单时可直接附上的一句话

按本仓库的归档约定执行。开测前给出计划，每测完一个部分就把脱敏报告和截图按项目、模块、轮次提交并推送，回传公开链接和 SHA。

## task-dispatcher 顺序派单与验收回执约定

以后要把多模块验收（如 `project-progress.json` 中的 M00–M16）交给 `task-dispatcher` 按顺序自动执行时，**必须**按以下结构生成计划 JSON（存放在 `plans/<项目>/` 下），再通过 `POST /v1/plans` 或 `submit-plan <plan.json>` 提交：

```json
{
  "version": 1,
  "sequential": true,
  "workdir": "mir2ei-test-reports",
  "tools": ["read", "bash", "edit", "write"],
  "lease_seconds": 3600,
  "max_attempts": 1,
  "require_verdict": true,
  "tasks": [
    {
      "id": "zircon-m00",
      "title": "M00 建立隔离测试服基线",
      "prompt": "按 plans/zircon/m00.md 与 AGENTS.md 归档约定执行：1) ... 2) 产出脱敏报告到 reports/zircon/m00/<date>-<run>/README.md 并提交推送；3) 更新 project-progress.json 对应条目状态与进度。"
    },
    {
      "id": "zircon-m01",
      "title": "M01 账号与基础移动验收",
      "prompt": "按 plans/zircon/m01.md 与 AGENTS.md 归档约定执行：..."
    }
  ]
}
```

### 生成与执行硬性规则

1. **必须串行依赖（遇阻即停）**：默认 `"sequential": true`（或显式写 `"depends_on": ["<前置id>"]`）。只有前置任务状态变为 `done`（`verdict: "passed"`），后一个模块才会被认领；若前置返回 `blocked` 或 `failed`，后续所有模块自动暂停，绝不跳过硬跑。
2. **必须开启机器回执（`"require_verdict": true`）**：不可仅凭 agent 退出码 0 判通过。执行者在结束前必须按 worker 提供的路径写入 `verdict.json`：
   - `"verdict": "passed"`：所有验收项均已实测通过，且报告与证据已按本文件要求归档。
   - `"verdict": "blocked"`：存在前置条件或环境阻塞，未完成收口（dispatcher 会立即停住流水线且不盲目重试，等待人工解除阻塞后 `POST /v1/tasks/<id>/retry`）。
   - `"verdict": "failed"`：用例明确失败。
   - `"artifacts"`：填入本次产出的报告路径、提交 SHA 或公开链接列表。
3. **单任务粒度控制在 10–30 分钟内**：`lease_seconds` 建议 `3600`；过大的模块（如同时包含多套子系统）应拆分为 `zircon-m03a`、`zircon-m03b` 等子任务串行链接，避免单次运行过长。
4. **Prompt 必须自包含**：每个 `tasks[].prompt` 不能只写一句标题，必须明确引用对应计划文档路径（`plans/<项目>/<模块>.md`）、验收通过条件、报告落盘路径。
5. **进度文件由 broker 自动更新**：计划中填写 `progress_file` 与每个子任务的 `progress_item`（如 `zircon-m01`），执行者不要手改 `project-progress.json`；broker 会按子任务完成比例自动更新 `progress` 与 `status`。
6. **拆单细则**：将大模块拆成 10–25 分钟原子子任务时，严格按 [任务超细粒度拆分规范](plans/zircon/TASK_DECOMPOSITION_SPEC.md) 生成计划 JSON。
7. **可幂等重提**：每个子任务使用稳定可读的 `id`（如 `zircon-m01-01`）；已提交或已完成的 `id` 在重复调用 `submit-plan` 时会自动跳过。
