# CLI Runtime：接入游戏内输入与输出

[首页](../../Home) · [本组目录](README) · [命令注册](CLI) · [会话与参数](会话输出与自定义参数)

本页从场景配置开始，将游戏内输入交给 PMR CLI，并把执行反馈显示到 UI。CLI 执行服务与现成的 TMP 输入组件 `CLIRuntimeHelper` 均由框架核心提供，源码位于 `CLIRunTimeCore/`，统一编译入 `PMRFramework`，无需安装 PMR UI 模块。

## 1. 选择接入方式

| 情况 | 采用方式 | 需要的程序集 |
| --- | --- | --- |
| 希望直接配置 TMP 输入、按钮、补全和历史 | 使用框架内置 `CLIRuntimeHelper` | Helper 属于 `PMRFramework`；核心直接引用 `Unity.TextMeshPro`、`UnityEngine.UI` |
| 已有输入或控制台，仅希望提交文字并接收反馈 | 使用下文的 `RuntimeCliInput` 适配器 | `PMRFramework`；实际 UI 使用自己的程序集 |
| 自动化工具或业务入口需要隔离的权限和撤销历史 | 由该业务入口创建独立 `PMR_CliSession` | `PMRFramework` |

默认运行时通道由框架管理。同一核心上的多个 UI 会共享这条通道的权限、执行状态、输出和撤销历史。独立会话的历史隔离，但仍调用同一宿主上的 Command 实例。

## 2. 准备场景和业务命令

1. 按[接入指南](../../01-快速开始/接入指南)安装框架、Addressables、uGUI 与 TextMeshPro。在启动场景选择 `GameObject > PMR_Framework > MainFrameWork`，只保留一个全局入口。
2. 自定义业务 asmdef 引用 `PMRFramework`。以下脚本放在项目业务目录，分别保存为同名文件，不放入框架目录或 `Editor` 目录。
3. 新增代码后等待 Unity 编译完成。下面三个类型有注册特性，框架会自动创建；不需要另外 `new`、`CreateSystem` 或注册同一 Command。

`WikiCounterModel.cs`：

```csharp
using PMR;
using PMR_Model;

[RegisterModel(FrameworkType.Main)]
public sealed class WikiCounterModel : PMR_BaseModel
{
    public int Value;
}
```

`WikiCounterSystem.cs`：

```csharp
using PMR;

[RegisterSystem(FrameworkType.Main)]
public sealed class WikiCounterSystem : PMR_BaseSystem
{
    public bool TryAdjust(long delta)
    {
        var model = GetLocalModel<WikiCounterModel>();
        if (model == null) return false;
        long next = (long)model.Value + delta;
        if (next < int.MinValue || next > int.MaxValue) return false;
        model.Value = (int)next;
        return true;
    }
}
```

`WikiAdjustCounterCommand.cs`：

```csharp
using PMR;

[RegisterCLICommand(typeof(WikiCounterSystem), "wiki_counter", "<变化量>", "Wiki")]
public sealed class WikiAdjustCounterCommand : CliCommand<WikiCounterSystem, int>
{
    protected override bool OnExecute(WikiCounterSystem system, int amount)
    {
        var target = MainFrameWork.GetModel<WikiCounterModel>();
        if (target == null || !system.TryAdjust(amount)) return false;

        RegisterUndo(host =>
            ReferenceEquals(MainFrameWork.GetModel<WikiCounterModel>(), target)
            && host.TryAdjust(-(long)amount));
        CliOutput.TryWrite("当前计数：" + target.Value);
        return true;
    }
}
```

此命令与普通 Command 共用统一执行器，成功后进入发起会话的历史；直接使用 System.ExecuteCommand 调用则进入该 System 的独立历史。撤销保存本次变化量与目标身份；`-(long)amount` 避免对 `int.MinValue` 直接取负溢出。生产业务还应在 System / Command 中检查操作权限、目标轮次和反向操作的前提。

## 3. 使用现成的 CLIRuntimeHelper

### 安装与组件位置

框架核心包含 `CLIRunTimeCore/CLIRuntimeHelper.cs`，直接编译入 `PMRFramework`。通过 Unity Package Manager 满足核心的 Addressables、uGUI 和 TextMeshPro 依赖；Unity 6 中 TMP 由 uGUI 包提供。首次使用 TMP 输入框时，按 Unity 提示导入 TMP Essential Resources。

业务 asmdef 只为引用 `CLIRuntimeHelper` 类型时添加 `PMRFramework` 即可；若业务脚本直接声明 `TMP_InputField`、`TMP_Text` 或 `Button`，再显式引用 `Unity.TextMeshPro`、`UnityEngine.UI`。只在 Inspector 挂载组件无需在业务代码中声明这些类型。

### 配置 Inspector

1. 在 Canvas 中准备 `TMP_InputField`、可选提交 `Button`、提示 `TMP_Text`、输出 `TMP_Text`。场景应有适配当前 Unity 输入方案的 EventSystem。
2. 在输入区物体上添加 `PMR > CLI > CLI Runtime Helper`（类名 `PMR.CLIRuntimeHelper`）。
3. 逐一拖入引用：

| Inspector 字段 | 连接对象 | 行为 |
| --- | --- | --- |
| Input | TMP 输入框 | 接收 Enter 提交、Tab 补全、↑↓ 输入历史；启用时关闭富文本输入 |
| Submit Button | 可选按钮 | 点击提交 Input 当前文字 |
| Hint Text | 可选 TMP 文本 | 显示补全、权限状态和即时失败提示 |
| Output Text | 可选 TMP 文本 | 显示最新一条输出，按 Info / Warning / Error 设置颜色 |
| On Text Input | 可选 `UnityEvent<string>` | 将普通文字交回现有业务；由业务决定何时清空输入框 |
| On Output | 可选 `UnityEvent<string>` | 将当前通道输出追加到自有滚动记录 |
| On Log | 可选 `UnityEvent<CliLogEntry>` | 接收含等级的完整日志条目 |

Helper 会自动绑定与解绑输入框、按钮事件。不要再在 Input 的 On Submit 或 Button 的 On Click 中重复连接 `Send`、`Submit`，否则同一次交互会提交两次。需要外部入口时，可调用 `Submit(string)`；补全/历史入口为 `CompleteInput()`、`PreviousInput()`、`NextInput()`，复制最新输出为 `CopyLastOutput()`。

`Output Text` 只显示最新消息，不是完整滚动日志。需要列表时，使用 `On Output` / `On Log` 接入自己的记录 UI。输入历史最多 100 项，区别于核心每通道 200 条输出和 5 条撤销记录。

### 输入分流与 UI 生命周期

- 普通文本通过 `On Text Input` 原样返回，不自动清空。聊天或搜索等业务成功处理后自行清空输入框。
- 以 `/` 开头的输入始终由 Helper 消费，包括未知命令、权限不足或核心缺失。不要把这些失败输入继续发送为聊天消息。
- Helper 提交前会去掉首尾空白；命令提交后清空输入并恢复焦点。取消的输入不会提交。
- 禁用或销毁 Helper 只解绑 UI 和核心事件，不销毁核心、不重置默认通道，也不取消已经开始的业务。重新打开时会接回核心；关闭期间已发出的消息不会自动重播到 Output Text。
- 不要将网络收到的文字再送入 `Submit`。Helper 没有房间、网络或登录会话配置。

业务生命周期确需撤销权限并丢弃默认通道撤销历史时，由业务所有者调用 `core.ResetRuntimeInput()`。此操作不会回滚已完成业务，也不会清除已有输出日志；不要因关闭 UI 就调用它。

## 4. 只用核心接入已有输入

已有自己的输入框或控制台时，可将以下文件保存为 `RuntimeCliInput.cs`，挂到项目自己的输入区。适配器代码只引用框架与 Unity；使用前仍要满足 `PMRFramework` 自身的 uGUI/TMP 等程序集依赖。它与框架内置 Helper 都无需 PMR UI 模块：

```csharp
using System;
using System.Threading.Tasks;
using PMR;
using UnityEngine;
using UnityEngine.Events;

public sealed class RuntimeCliInput : MonoBehaviour
{
    [SerializeField] private UnityEvent<string> onOutput = new UnityEvent<string>();
    [SerializeField] private UnityEvent<string> onTextInput = new UnityEvent<string>();
    private CLIRunTimeCore core;

    public CliExecutionResult LastExecution { get; private set; }
    public Task Pending => core?.Pending ?? Task.CompletedTask;

    private void OnEnable() => RefreshCore();
    private void Update() => RefreshCore();

    private void RefreshCore()
    {
        var framework = PMR_Framework.Instance;
        var next = framework != null && framework.IsInitialized ? framework.CLI : null;
        if (next != null && next.IsDisposed) next = null;
        if (ReferenceEquals(core, next)) return;
        DetachCore();
        core = next;
        if (core != null) core.Output += ShowOutput;
    }

    public void Submit(string text)
    {
        if (!isActiveAndEnabled || string.IsNullOrWhiteSpace(text)) return;
        string command = text.Trim();
        if (!command.StartsWith("/", StringComparison.Ordinal))
        {
            onTextInput.Invoke(text);
            return;
        }

        RefreshCore();
        if (core == null)
        {
            ShowOutput("CLI 核心尚未初始化，请检查 MainFrameWork。");
            return; // slash 输入已经消费，不转发到普通文本入口。
        }
        LastExecution = core.Dispatch(command);
        // Dispatch 会经 Output 发布反馈，不要再次打印 LastExecution.Message。
    }

    public string[] Suggestions(string text)
    {
        RefreshCore();
        return core?.Suggestions(text) ?? Array.Empty<string>();
    }

    public void UndoLast()
    {
        RefreshCore();
        if (core != null) LastExecution = core.Undo();
    }

    private void ShowOutput(string message) => onOutput.Invoke(message);

    private void DetachCore()
    {
        if (core != null) core.Output -= ShowOutput;
        core = null;
    }

    private void OnDisable() => DetachCore();
    private void OnDestroy() => DetachCore();
}
```

Inspector 接线：

1. 在输入框 `On Submit (String)` 中添加该组件，选择 **Dynamic string → RuntimeCliInput.Submit**。若已有统一提交逻辑，由该逻辑调用 `Submit` 即可，避免重复连接。
2. 在组件 `On Output` 中添加输出 TMP 文本，选择动态字符串设置 `text`，或连接到自有 `Append(string)` 方法。连接 `text` 只保留最新一条。
3. 按需将 `On Text Input` 连接到普通文字业务。示例不会清空输入、维护输入历史或管理焦点，这些由已有 UI 承担；需要现成行为时使用第 3 节 Helper。
4. 现有按钮若需要提交，使用自己的控制器读取输入框文字后调用 `Submit(input.text)`；可将撤销按钮直接连接 `UndoLast()`。

代码使用就绪检查并在框架出现后绑定，避免依赖普通 MonoBehaviour 的 Awake / Start 与 `MainFrameWork` 的执行顺序。持有的核心只用于调用与事件订阅；不自行创建核心，不从 UI 调用 `core.Dispose()`。

## 5. 进入 Play Mode 验证

使用上述任一 UI 方案，先在 Editor Play Mode 或 Development Build 验证：

```text
/gm -1
/Wiki Help
/wiki_counter 5
/undo
```

预期：开启当前运行时通道的调试权限；Wiki 帮助包含 `/wiki_counter`；执行时显示“当前计数：5”；撤销后 `MainFrameWork.GetModel<WikiCounterModel>().Value` 回到 0。可在 [Model Panel](../../03-调试工具/01-运行实例/ModelPanel) 中核对实际数据。

再提交普通文字与不存在的 `/missing`：前者交给 `On Text Input`，后者在本地显示未知命令，不进入普通文本业务。禁用再启用输入区后，默认通道的历史和权限仍由框架保留。

默认 `RuntimeAuthority` 是 `() => Debug.isDebugBuild`。正式非开发 Player 默认拒绝开启调试权限；如产品确需其他授权，由业务启动流程为 `core.RuntimeAuthority` 设置一个实时检查权限的谓词。不要在 UI 上写 `() => true` 作为通用解决方案。授权谓词为 true 后，当前通道仍须执行 `/gm -1` 才能调用业务命令；所有公开的业务 Command 都需要该门禁。

## 6. 独立会话：自动化或业务自有控制台

已有 UI 优先复用默认运行时通道。确需独立权限、输出与撤销历史时，由其业务所有者通过核心创建会话，并在所有者结束时释放：

```csharp
using System;
using PMR;

public sealed class OwnedCliConsole : IDisposable
{
    private readonly PMR_CliSession session;
    private readonly Action<string> show;

    // core 须来自已初始化的 PMR_Framework.Instance.CLI。
    public OwnedCliConsole(CLIRunTimeCore core, Func<bool> isAuthority,
        Action<string> showOutput)
    {
        show = showOutput ?? (_ => { });
        session = core.CreateSession(isAuthority: isAuthority);
        session.Output += show;
    }

    public bool TryHandle(string text)
    {
        // 调用者收到 true 后，不能再将该输入当普通文字转发。
        if (session.IsDisposed)
            return text != null && text.StartsWith("/", StringComparison.Ordinal);
        return session.TryHandle(text);
    }

    public PMR_CliSession Session => session;
    public void ResetAuthorityAndUndo() => session.Reset();

    public void Dispose()
    {
        session.Output -= show;
        session.Dispose();
    }
}
```

创建后在这条会话提交 `/gm -1`，再提交业务命令。`isAuthority` 省略时默认为 false；它应查询当前有效的业务授权。`TryHandle` 返回 true 仅表示识别并消费 slash 输入，不表示执行成功；从 `Session.LastExecution` 获取结果，异步时等待 `Session.Pending`。`PMR_CliSession.TryHandle` 不替调用者 Trim 输入，命令必须从字符串第一个字符 `/` 开始。

`session.Reset()` 关闭门禁、丢弃撤销凭据并使此前异步反馈失效，保留已有输出日志；`session.ClearHistory()` 才清除输出。重置和释放都不会自动取消或回滚已发生的业务。框架关闭时也会释放所有所属会话，调用者不应继续使用旧引用。

可给 `CreateSession(systems: () => selectedHosts, isAuthority: ...)` 提供自有宿主集合，缩小范围或明确选择叠加场景。集合中的宿主仍须由同一框架注册、完成初始化且持有对应 Command；这不是注册或创建入口。

## 7. 范围、结果与常见问题

| 现象 | 检查方式 |
| --- | --- |
| `CLIRuntimeHelper` 找不到 | 检查框架核心 `CLIRunTimeCore/CLIRuntimeHelper.cs`、`PMRFramework` 引用、uGUI/TMP 依赖和编译错误；无需安装 PMR UI |
| 不知道何时获取 CLI | 检查 `PMR_Framework.Instance != null`、`IsInitialized`、`CLI != null` 且未释放；可以使用 `MainFrameWork.Ready` 或上例延迟绑定 |
| `/help` 有输出，业务命令不显示 | 当前通道先 `/gm -1`；再检查宿主注册、初始化和作用域。帮助会过滤权限不足或不可用的宿主 |
| 开启 GM 被拒绝 | 检查该通道的授权谓词。Runtime 默认看 Development Build，Editor 控制台另有开发者会话 |
| `HOST_UNAVAILABLE` | 直接调用不会创建宿主。检查 System 是否已就绪、尚未注销，并落在会话范围内 |
| 叠加场景命令缺失 | 默认 `CurrentSystems()` 只包含 Global 和 Unity active scene；当前实现按注册 `SceneName` 与 active scene 名称比较，而 Scene 注册使用 `FrameworkKey`。默认筛选下应令 key 与场景名称一致，或显式提供宿主集合 |
| `AMBIGUOUS_COMMAND` | 同名命令/别名或同一命令多个宿主进入范围；缩小显式会话宿主集合或更正名称 |
| 一次点击执行两次 | Helper 已绑定按钮/Input；检查 Inspector 或控制器是否又注册了相同提交监听 |
| 执行反馈显示两次 | 已订阅 Output 后又手动打印 `result.Message`，或把 `CliOutput.TryWrite` 成功接收的消息再次发送到其他出口 |
| Editor CLI 撤销不到游戏内操作 | Editor CLI / System Panel / MCP 共享编辑器会话；游戏内默认通道与显式会话各自维护历史，须从原通道撤销 |
| 返回 true 却执行失败 | `TryHandle` 表示消费输入；读取结果的 `Code`、`Completed`、`HasBusinessResult`、`BusinessSucceeded` |
| `BUSY` 或结果仍为 `RUNNING` | 等待原通道 `Pending`，再读原 `CliExecutionResult`；具体规则见[异步命令与执行结果](异步命令与执行结果) |

当前核心 `CLIRunTimeCore` 提供 `Dispatch`，没有 `TryHandle` / `TryHandleInput`、`LastExecution` 或 `ReleaseSession`。`TryHandle`、`LastExecution` 在 `PMR_CliSession` 与 `CLIRuntimeHelper` 上；核心调用方保存 `Dispatch` 返回值，显式会话通过 `session.Dispose()` 释放。

核对源码：`Core/Runtime/PMR_Framework.cs`，核心 `CLIRunTimeCore/` 下的 `CLIRunTimeCore.cs`、`CLIRuntimeHelper.cs`、`PMR_CliSession.cs`、`CliExecutionResult.cs`，以及框架根目录 `PMRFramework.asmdef`。CLI 与 Helper 统一归框架核心。
