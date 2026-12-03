# Zircon hx90 M00 隔离构建检查

- 日期和时区：2026-12-03 23:03 JST
- 客户端 / 服务端源码 SHA：`2a69faeb27129fc129a6c9724818c88db7227103`
- 平台、版本和模式：hx90 Linux；.NET SDK `10.0.403`；Godot Mono `4.6.3`。仅构建，不启动游戏服务或客户端
- 测试数据：只读核对静态 System.db 来源；未创建或打开用户数据库
- 计划： [Zircon M00 环境与三职业普通角色计划](../../../../plans/zircon/m00-environment.md)
- 总结：ServerCore 与 GodotClient 的隔离构建子项通过；M00 整体 `BLOCKED`

## 构建子项

| 用例 | 类型 | 操作 | 预期 | 实际 | 状态 | 证据 |
|---|---|---|---|---|---|---|
| T01a ServerCore 构建 | 构建 | `dotnet build ServerCore/ServerCore.csproj`，产物定向到本轮独立临时输出目录 | 编译完成，0 errors | 成功，0 warnings、0 errors；生成产物位于隔离输出目录，默认服务输出目录未生成本轮 ServerCore.dll | `PASS`（仅构建子项） | 构建摘要 |
| T01b GodotClient 构建 | 构建 | `dotnet build GodotClient/ZirconClient.csproj`，产物定向到本轮独立临时输出目录 | 编译完成，0 errors | 成功，0 errors；有 6 条编译警告：4 条 nullable annotation context（CS8632）、2 条未使用局部变量（CS0219） | `PASS`（仅构建子项） | 构建摘要 |
| T01c 四处静态 System.db 基线 | 静态 | 核对四处规定来源的存在、大小和 SHA-256 | 四处可核对且一致 | 三份可读副本 SHA-256 一致；一份历史 ServerCore 位置副本缺失，四路径检查未完成 | `BLOCKED` | 脱敏文件属性/摘要记录 |
| M00 服务门与三端注册 | 未执行 | 按公开 M00 计划继续 | 先完成专项交接和运行门，再建空白用户库并通过真实界面注册三职业 | PC UI 专项验收台账仍进行中；其工作树本轮有未提交修改。没有启动本轮服务/客户端；测试凭据尚未加载 | `BLOCKED` | 无客户端截图 |

## 隔离与资源检查

- 两项构建均使用独立临时输出位置；编译未写入默认 ServerCore 输出目录，也未启动任何服务进程。
- System.db 可读来源中有三份内容摘要相同，历史 ServerCore 路径副本缺失。MirDB 运行时从应用程序目录下的 `Database/System.db` 与 `Database/Users.db` 读写；因此历史路径缺失本身不是固定的运行时路径依赖，但 M00 四来源基线仍不能记为通过。
- 23:04 JST 快照：CPU PSI some avg10 `0.09%`；load `1.97/1.76/2.06`；可用内存约 `41.8 GiB`。没有相关游戏端口监听或 ServerCore/Godot 客户端；一个 dotnet MSBuild 节点属于本轮构建宿主，不是游戏服务器。
- PC UI 专项工作区有两个未提交源码改动，覆盖台账仍标记进行中。受保护账号配置不可用。未复制数据库、未操作 UI 专项数据或文件。
- 本轮没有游戏画面，无截图适合发布。公开内容只含合成角色别名和脱敏构建/门槛摘要。

## 下一步

等待 PC UI 专项结束及明确交接；确认工作区 clean，运行资源门连续十分钟达标，并使受保护测试凭据可用。重新核对四处静态库来源。随后按计划只创建一套 loopback 隔离服和空白用户库，通过实际进程 cwd、监听及打开文件确认隔离，再逐台注册三个普通角色。构建通过只证明编译，不计作 M00 实机通过。