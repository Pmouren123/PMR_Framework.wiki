# AI 包管理接口

[首页](../Home) · [包管理与扩展](README) · [包管理器使用指南](包管理器使用指南)

安装 Unity MCP 后，通过 `pmr_package` 查询和维护 PMR 包；底层入口是框架的 `PMR.Editor.PMR_ModulePackageAI.Execute(string requestJson)`。返回值使用 `ok`、`code`、`message`，判断业务结果时不要套用 Unity 工具的 `success` 字段。

## 查询与安装流程

1. 确认 Unity 编译完成，用 `status` 检查包管理状态。
2. 用 `list(scope="official", query="UI")` 等查询发现官方模块，再用 `get` 确认真实 ID、依赖和安装状态。
3. 用返回的准确 ID 调用 `download`，先取得预检结果，再用 `confirm=true` 执行已核对的安装。
4. 等待资源刷新、编译完成，检查本地状态并按模块 README 接入。

`download` 使用注册的 Git 来源下载并安装到 `Modules`；`install` 是兼容入口。依赖不会自动安装，需要明确安装或使用包管理器窗口的依赖计划。

## 更新与卸载

| 操作 | 约定 |
| --- | --- |
| `check_updates` | 检查来源变化，不替换本地工作目录 |
| `update` / `update_framework` | 先预检，执行需要 `confirm=true` 和 `overwrite=true`；框架更新保留 `Modules` |
| `uninstall` | 仅支持记录为外部导入、直接位于 `Modules` 下的工作目录；确认请求必须携带预检返回的准确 `workspacePath` |

若响应包含 `refreshQueued=true`，先等待 Unity 刷新与编译，再发后续依赖请求。写入中断后先查询当前状态，避免重复执行。具体字段以框架 `Schemas/pmr-package-ai.schema.json` 和 `Skills/pmr-package-ai/references/api.md` 为准。
