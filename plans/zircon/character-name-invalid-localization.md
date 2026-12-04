# 建角非法角色名提示：实屏验证计划

- 目标与范围：在经典 PC 建角界面输入被服务端规则拒绝的角色名，核对 `NewCharacterResult.BadCharacterName` 是否显示中文 EI 错误提示并留在建角界面。
- 对应源码版本或分支：Zircon `fix/npc-dialog-layout-20261202`，提交 `857440a8d1cb54c73c1b31be2aded60d25f5ef68`。
- 测试环境、客户端数量、角色与数据准备：临时 Git worktree 和 ServerCore 输出根；System.db 只读副本、临时 Users.db；服务端仅绑定 `127.0.0.1`。一个 GUI 注册的合成账号和一个合法角色 `NameProbe`。凭据存权限 0600 的临时文件，仅在客户端 GUI 输入，不放命令行或报告。
- 执行顺序、分工及前置条件：核对服务进程工作目录、回环监听与临时数据库路径；GUI 注册、登录并创建 `NameProbe`；打开创建角色界面，输入含非法标点的 `Bad!Name` 并提交；截取错误提示；确认后验证仍在建角界面且未创建新角色；停服并读回临时库，清理临时数据。

| 用例 | 操作步骤 | 预期结果 | 要保留的证据 |
|---|---|---|---|
| T01 | 创建合法角色 `NameProbe` | 创建成功，选角页显示该角色 | 脱敏选角状态摘要 |
| T02 | 在建角界面提交 `Bad!Name` | ServerCore 返回 `BadCharacterName`；经典 EI 对话框显示“此角色名不正确。”并留在建角界面 | 真实客户端截图与脱敏响应摘要 |
| T03 | 关闭提示后停服并读回临时库 | 仍只有 1 个角色，未创建非法角色 | 只记录角色计数 |

T02 只有真实服务端拒绝且客户端显示中文提示才判 PASS；若客户端本地拦截，需记录实际路径并判该包边界未覆盖。隔离条件无法证明时记录 BLOCKED。报告交付到 `reports/zircon/classic-ui-chinese/2026-12-04-character-name-invalid-localization-r01/`。