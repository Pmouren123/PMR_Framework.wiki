# 命令与 CLI

[首页](../../Home) · [上级目录](../README)

封装明确的业务操作，并通过代码或文本执行、查看结果和撤销。

| 页面 | 内容 |
| --- | --- |
| [Command · 执行与撤销](Command) | 宿主托管、逐次 RegisterUndo 凭据、System/CLI/编辑器历史与完整示例 |
| [CLI · 文本调用](CLI) | 命令公开、帮助、会话、结果与历史 |
| [EditorCommand · 编辑器命令](EditorCommand) | 离线执行、内置工具命令、自定义命令与结构化 AI 调用 |
| [EditorCommand 路径映射](EditorCommand路径映射) | 每命令独立 SO、名称映射、MCP 修改与版本冲突 |
| [CLI Runtime · 游戏内接入](CLI运行时接入) | 从场景准备到 Helper 接线、核心适配器、输入分流、权限与独立会话 |
| [异步命令与执行结果](异步命令与执行结果) | AsyncCliCommand、等待 Pending、结果字段和并发失效 |
| [会话、输出与自定义参数](会话输出与自定义参数) | 默认通道与独立会话 API、输出路由、复杂参数和结果码 |

第一次使用建议先阅读 Command 和 CLI，再按 CLI Runtime 接入自己的输入。只在编辑器调试时，可使用 [CLI 控制台](../../03-调试工具/02-命令调试/CLIConsole) 和 [命令查询窗口](../../03-调试工具/02-命令调试/CLICommandQuery)。
