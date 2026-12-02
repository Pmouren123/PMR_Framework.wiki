# CLI 控制台

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用于什么

输入文本命令执行已公开的业务或编辑器操作，查看反馈，并撤销最近有凭据的操作。适合快速测试和重复执行调试指令。

## 打开方式

选择 `PMR_Framework > Debug > PMR CLI`。不进入 Play Mode 也能执行 [EditorCommand](../../02-核心功能/04-命令与CLI/EditorCommand)；System 托管的运行时命令需要进入 Play Mode 并等待框架和宿主就绪。

## 怎么用

1. 输入 `editor.echo test` 验证 Editor 通道，或输入 `SelectionInfo` 查看选中对象。
2. 调用运行时业务前，进入 Play Mode 并输入 `/gm -1`，开启当前编辑器通道的调试调用。
3. 输入 `/help` 查看可用命令与分类，输入命令及参数后按 Enter 执行；Tab 补全，上下方向键查看输入历史。
4. 用日志等级筛选输出，选中记录查看完整多行详情，需要时复制。
5. 输入 `/undo` 或点击“撤销上一条”，撤销当前通道最新入栈凭据。

编辑器控制台可省略前导 `/`；传给 AI 桥 execute 的文本仍使用完整 slash 命令。

| 输入 | 用途 |
| --- | --- |
| `/help 2` | 查看帮助第 2 页，每页 10 项 |
| `/Demo Help` | 查看 Demo 分类，需已有对应命令 |
| `ToolBarUse Window/General/Console` | 执行完整 Unity 菜单路径 |
| `AssetPing "Assets/My Folder/Config.asset"` | 在 Project 中定位资源 |
| `/gm 0` | 关闭当前通道的运行时调试门禁 |
| `/clear` | 清除当前控制台输出 |

展开“EditorCommand 路径映射”，可选择支持映射的命令，创建或编辑其独立 SO。详细步骤与 AI 修改接口见 [EditorCommand 路径映射](../../02-核心功能/04-命令与CLI/EditorCommand路径映射)。

## 注意事项

- 运行时命令的帮助和补全按宿主就绪状态、当前作用域与权限显示；EditorCommand 无需宿主和 `/gm -1`。
- 控制台与 [System Panel](../01-运行实例/SystemPanel)、CLI AI 桥共用编辑器历史，最多保留 5 条执行成功、非只读且有 `RegisterUndo` 凭据的记录。
- 只能撤销最新入栈记录；撤销被拒绝时不能跳过该记录。失败、只读和无凭据执行不入栈、不占容量，也不改变之前的撤销目标。连续撤销示例见 [Command](../../02-核心功能/04-命令与CLI/Command)。
- 输出最多保留 200 条，独立于撤销容量。工具栏清除按钮只清除输出。
- 编辑器通道与默认运行时 CLI 的历史独立。异步操作未完成时，先等待完成再执行或撤销。
- 关闭窗口不会释放共享会话；活动场景或运行时核心变化会重置或替换会话，旧撤销凭据随之失效，不会自动回滚业务。

## 与游戏内控制台的关系

这个窗口只在 Unity Editor 中使用，通过 `CLIEditorCore.Shared` 管理共享会话：离线时可用 EditorCommand，运行时核心就绪后连接它并加入已就绪宿主的业务命令。它不是 Player 内的输入 UI。游戏内接法见 [CLI 运行时接入](../../02-核心功能/04-命令与CLI/CLI运行时接入)。

Editor 通道与默认运行时通道分别记录输出、调试权限开关和撤销历史。在 Editor 输入 `/gm -1` 不会替游戏 UI 开启权限，Editor 输出也不会自动出现在游戏聊天框中。两边调用的是相同宿主上的业务 Command，因此仍会改变同一份业务状态。

源码依据：`Editor/CLIEditorCore/PMR_CliWindow.cs`、`CLIEditorCore.cs`、`PMR_CLIBridge.cs`。
