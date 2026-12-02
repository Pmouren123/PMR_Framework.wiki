# CLI：文本调用业务命令

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用来做什么

PMR CLI 通过文本调用已经由 System 托管的 Command，提供帮助查询、参数输入、执行反馈和撤销。适合调试、GM 操作或项目自己的控制台入口。编辑器还支持不依赖 System 和 Play Mode 的 [EditorCommand](EditorCommand)，使用同一个控制台和结构化桥接接口。

需要把 CLI 接到游戏内输入框时，按 [CLI Runtime 接入](CLI运行时接入)配置：核心随 `MainFrameWork` 初始化，TMP 输入 Helper 同属框架 `CLIRunTimeCore`，使用 `PMRFramework`，无需安装 PMR UI 模块。下面介绍命令声明与调用约定。

## 公开一个命令

在已有 Command 类上，用下列特性替换普通 `RegisterCommand`：

```csharp
[RegisterCLICommand(typeof(CounterSystem), "counter", "<变化量>",
    Tag = "Demo", Aliases = new[] { "计数" })]
```

这同时声明宿主和文本入口。可以输入 `/counter 10` 或 `/计数 10`；`Tag` 只决定 CLI 帮助分类。

面板的 `CommandAlias`、`CommandTag` 另行设置。继承 `CliCommand` 不会自动公开文本入口。

所有 Command 基类都在修改成功后调用 `RegisterUndo(...)`，为本次执行保存独立撤销凭据。普通基类使用无参 bool 回调，类型化 CLI 基类支持 `host => ...` 回调；无需额外撤销特性或 Undo 重写。完整示例与历史规则见 [Command：执行与撤销](Command)。

## 常用指令

进入 Play Mode，打开 `PMR_Framework > Debug > PMR CLI`：

| 输入 | 用途 |
| --- | --- |
| `/gm -1` / `/gm 0` | 开启或关闭当前通道的调试调用 |
| `/help` / `/help 2` | 查看帮助或指定页，每页 10 项 |
| `/Demo Help` | 查看 Demo 帮助分类 |
| `/counter 10` | 调用已注册的业务命令 |
| `/undo` | 撤销当前通道最新一条有凭据的记录 |
| `/clear` | 清除当前输出 |

默认参数转换支持一个基础数值、布尔、字符、枚举或字符串参数；复杂文本语法可实现 `ICliArgumentCommand`。

## 从代码调用

框架就绪后，复用它持有的核心：

```csharp
var cli = PMR_Framework.Instance.CLI;
CliExecutionResult result = cli.Dispatch("/help");
string[] suggestions = cli.Suggestions("/co");
```

使用前先确认框架已初始化且核心未释放。订阅 `cli.Output` 接收字符串反馈，或订阅 `cli.Logged` 接收分级日志；UI 关闭时解绑事件，核心由框架释放。`CLIRunTimeCore` 不提供 `TryHandleInput`；混合输入可自行按 `/` 分流，或使用 Helper / 独立会话的 `TryHandle`。完整可接线脚本见 [CLI Runtime 接入](CLI运行时接入)。

异步命令应等待完成后再读取结果。判断业务成功使用 `Completed`、`HasBusinessResult`、`BusinessSucceeded`；`Succeeded` 也包含“已调用但无业务结果”的 `INVOKED`。

## 权限、范围与撤销

- 默认运行时调试权限由 `Debug.isDebugBuild` 决定，可用 `RuntimeAuthority` 自定义；`/gm -1` 仅在权限允许时生效。
- 默认查询 Global 和 Unity 当前活动场景的已就绪 System；使用默认 Scene 筛选时，`FrameworkKey` 应与场景名称一致。自定义范围可通过 `CreateSession` 提供。
- 每个通道保留最多 200 条输出及最近 5 条执行成功、非只读且有 `RegisterUndo` 凭据的记录；只能撤销最新入栈记录。失败、只读和没有凭据的执行不占容量，也不影响之前的撤销记录。
- 编辑器 CLI 与 System Panel 共用历史；默认运行时通道、显式会话和各 System 的直接调用历史分别独立。异步未完成时不能撤销；会话重置不会自动回滚已提交的业务修改。
