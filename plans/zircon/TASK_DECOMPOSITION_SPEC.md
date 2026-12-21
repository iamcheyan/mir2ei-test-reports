# Zircon 验收任务超细粒度拆分规范（给拆单智能体）

本文档用于指导智能体把 `project-progress.json` 中的大模块（M00–M16）拆成**可直接交给 `task-dispatcher` 依次自动循环执行的超细粒度子任务计划 JSON**。

## 一、核心目标与运行机制

1. **为什么必须拆得很碎**：远端执行者（`grok-bot` 上的 `pi`）每次执行时间越长，越容易因环境波动、编译重试或上下文膨胀而卡住/超时。
2. **单任务硬指标**：
   - 每个子任务目标耗时 **10–25 分钟**，最坏不超过 30 分钟（`lease_seconds` 统一设为 `2400`，即 40 分钟安全冗余）。
   - 每个子任务只验证 **1–2 个紧密相关的最小功能点或用例**，不把多个不相关子系统塞进同一个任务。
   - **禁止**在每个子任务里从零摸索环境：先在 `M00` 固化一键检查/启动脚本，后续所有子任务开头只调用固定检查命令确认环境就绪。
3. **自动循环与自动改进度**：
   - 计划提交到 `task-dispatcher`（`POST /v1/plans` 或 `submit-plan`）后，pve 服务会**自动唤醒 `grok-bot` → 脱离式拉起 `pi` → 收到回执 → 自动更新 `project-progress.json` → 自动派发下一个子任务**。
   - **进度文件由 broker 自动维护**：子任务执行者 **不要手动修改 `project-progress.json`**！broker 会根据每个 `progress_item` 下已 `done` 的子任务占比自动计算 `progress`（0–100%）与 `status`（`planned` → `in_progress` → `done` / `blocked`）。
   - **遇阻即停**：只要任一子任务返回 `blocked` 或 `failed`，后续所有子任务自动暂停，不会白烧 token 往下硬跑。

---

## 二、拆分原则（越碎越好，但每个子任务必须可独立验收）

把 `project-progress.json` 中的每一个 `item`（如 `zircon-m01`）拆成 **3–6 个原子子任务**：

1. **命名规则**：`<item.id>-01`、`<item.id>-02`、`<item.id>-03`……（全部小写字母、数字、连字符，稳定不变，方便断点续跑与幂等重提）。
2. **绑定原模块 ID**：每个子任务必须填写 `"progress_item": "<item.id>"`（例如 `zircon-m01-01`、`zircon-m01-02`、`zircon-m01-03` 都填 `"progress_item": "zircon-m01"`），这样每完成 1 个，broker 就自动推进该模块进度，全部完成自动标为 `100% / done`。
3. **按“前置环境 → 单项实测 → 汇总归档”拆法示例**（以 `zircon-m01` 为例）：
   - `zircon-m01-01`：前置环境基线核验 + 账号登录与选角进入游戏
   - `zircon-m01-02`：角色移动、跑走切换与负重上限校验
   - `zircon-m01-03`：地图门传送与小地图/大地图界面核验
   - `zircon-m01-04`：回城卷/随机卷/神石传送与重登位置持久化核验
   - `zircon-m01-05`：整理 M01 脱敏报告与截图、核对证据、提交并推送到 `mir2ei-test-reports`
4. **能拆成静态/代码核对 vs 实机联机验收的，也拆开**：
   - 先跑不依赖 GUI/多客户端的静态与接口核验子任务（5–10 分钟）；
   - 再跑实机/多账号交互子任务（15–20 分钟）；
   - 最后用单独的收口子任务做汇总报告与脱敏检查。
5. **跳过已完成项**：若 `project-progress.json` 里某模块已部分完成（如 `zircon-m01` 已有部分记录），先检查已有报告，**只为未收口的部分生成子任务**，不要重复跑已通过的用例。

---

## 三、输出文件格式（必须严格遵守）

将拆好的计划保存为 JSON 文件，放在 `plans/zircon/` 下（例如 `plans/zircon/wave-0-1-plan.json`，按 Wave 分文件，避免单个文件过大）：

```json
{
  "version": 1,
  "sequential": true,
  "workdir": "mir2ei-test-reports",
  "tools": ["read", "bash", "edit", "write"],
  "lease_seconds": 2400,
  "max_attempts": 1,
  "require_verdict": true,
  "progress_file": "~/development/mir2ei-test-reports/project-progress.json",
  "tasks": [
    {
      "id": "zircon-m00-01",
      "progress_item": "zircon-m00",
      "title": "M00-01 核验并启动隔离测试服与可丢弃DB副本",
      "prompt": "..."
    },
    {
      "id": "zircon-m00-02",
      "progress_item": "zircon-m00",
      "title": "M00-02 建立三职业普通测试账号并验证联机基线",
      "prompt": "..."
    }
  ]
}
```

### 字段说明

| 字段 | 必填 | 说明 |
|---|---|---|
| `version` | 是 | 固定为 `1` |
| `sequential` | 是 | 固定为 `true`（自动把上一条任务设为下一条的 `depends_on`） |
| `workdir` | 是 | 相对于远端 `/workspace` 的子目录（如 `"mir2ei-test-reports"` 或 `"mir2ei"`） |
| `tools` | 是 | `["read", "bash", "edit", "write"]`（纯检查子任务可单独缩减为 `["read", "bash"]`） |
| `lease_seconds` | 是 | 建议 `2400`（40 分钟） |
| `max_attempts` | 是 | 建议 `1`（失败/阻塞立刻停下排查，不盲目重跑烧 token） |
| `require_verdict` | 是 | 固定为 `true`（强制校验 `verdict.json`，防假通过） |
| `progress_file` | 是 | broker 本机的 `project-progress.json` 路径（`~` 由 broker 展开为运行用户主目录），由 broker 自动回写 |
| `tasks[].id` | 是 | 稳定唯一 ID，格式 `<item.id>-01` |
| `tasks[].progress_item` | 是 | 对应 `project-progress.json` 里的 `item.id`（如 `zircon-m01`） |
| `tasks[].title` | 是 | 简短中文标题（≤ 60 字，会原样显示在唤醒通知里） |
| `tasks[].prompt` | 是 | 自包含的执行指令（见第四节要求，上限 8000 字符） |

---

## 四、每个 `tasks[].prompt` 必须包含的 5 项内容

不要只写一句模糊目标！每个子任务的 `prompt` 必须按以下模板写清楚：

1. **目标与范围**：本次只测哪 1–2 个具体点，明确“不要顺手做其他子任务的内容”；并在开头写明本轮执行授权（如：已获用户授权在当前 `grok-bot` 工作机执行隔离验收，以及允许提交推送的目标分支如 `handoff/hx90-20261212`），同时给出关键参考文档在 `/workspace` 下的准确路径（如 `../zircon-qa-docs/goal-list/00-总则.md`）。
2. **前置检查**：先执行什么命令确认测试服/DB/源码路径正常；若环境未就绪且 3 分钟内无法恢复，立刻在 `verdict.json` 返回 `"verdict": "blocked"` 并说明阻塞原因，不要死磕超时。
3. **具体步骤与通过标准**：列出要执行的动作和可观测的通过条件（命令输出、状态变化、截图要点）。
4. **产物落盘**：明确报告/日志写到 `reports/zircon/<模块>/<YYYY-MM-DD>-<子任务>/README.md`，遵守 `AGENTS.md` 的脱敏规则；**明确说明不要手动修改 `project-progress.json`**。
5. **回执要求**：提醒按系统附加的 `MANDATORY RECEIPT` 路径写入 `verdict.json`（`passed` / `blocked` / `failed` + 简短中文 `summary` + `artifacts` 列表）。

---

## 五、给拆单智能体的直接检查清单

生成完计划 JSON 后，请自检以下 6 点再交付：

- [ ] JSON 语法合法，可直接被 `json.load` 解析。
- [ ] 所有 `tasks[].id` 全局唯一且仅含 `[a-zA-Z0-9_.-]`。
- [ ] 每个子任务的 `progress_item` 与 `project-progress.json` 中的 `item.id` 完全一致。
- [ ] 没有任何子任务预计耗时超过 25 分钟；大模块均已拆成 3–6 个子任务。
- [ ] 每个 `prompt` 都自包含、带明确通过标准、带遇阻即停说明，且提醒不要手改 `project-progress.json`。
- [ ] `prompt` 与 `title` 中不包含任何密码、token、私密 URL 或真实个人凭据。
