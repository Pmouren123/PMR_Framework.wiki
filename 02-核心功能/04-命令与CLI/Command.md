# Command：执行与撤销操作

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用来做什么

Command 封装一次明确操作，由 System 持有，业务状态保存在 Model。业务代码、CLI 和调试面板调用同一宿主上的实例；每次执行的撤销凭据独立保存。

先看调用和历史的关系，可参考[命令执行与撤销时序图](../../07-框架架构图/04-命令执行与撤销)。

## 选择基类

| 基类 | 适用情况 | 实现入口 |
| --- | --- | --- |
| `PMR_Command.BaseCommand` | 无参操作 | `Execute()` |
| `PMR_Command.BaseCommand<T>` | 有参操作 | `Execute(T)` |
| `PMR.CliCommand<TSystem, TParameter>` | 类型化宿主与明确的业务结果 | `bool OnExecute(...)` |
| `PMR.AsyncCliCommand<TSystem, TParameter>` | 包含 await 的类型化业务操作 | `Task<bool> OnExecuteAsync(...)` |

`PMR_BaseCommand` / `PMR_BaseCommand<T>` 是普通基类的命名别名。所有基类都使用同一套 `CommandExecutor` 和逐次 `RegisterUndo` 凭据；CLI 专用基类也可以通过 System 调用，是否公开文本入口由注册特性决定。

## 注册与调用

每个具体 Command 使用独立同名文件、保留公开无参构造函数，并声明宿主：

```csharp
[RegisterCommand(typeof(CounterSystem))]
[CommandAlias("调整计数")]
[CommandTag("示例", "计数")]
[CommandInstruction("输入变化量，执行后可撤销本次调整。")]
```

需要文本调用时，用 `[RegisterCLICommand(typeof(CounterSystem), "counter", "<变化量>")]` 替换普通注册特性。框架为每个宿主分别创建实例；同一宿主对一个具体 Command 类型只持有一个实例。

宿主完成初始化后，通过托管入口执行：

```csharp
system.ExecuteCommand<AdjustCounterCommand, int>(10);
var undoResult = system.UndoCommand();
```

以上是调用形式，具体可运行示例见下一节。`GetCommand<T>()` 只取得已注册实例；未标记但需要按需创建的类型，可显式 `RegisterCommand<T>()`。查询和执行不会补建缺失命令。有参命令必须使用带参数入口，调用它的无参 `Execute()` 会抛异常。

## 完整示例：同一命令连续执行、逐次撤销

以下三个类型分别保存为同名脚本，放在项目业务目录。示例独立于接入指南中的计数类型，使用 Global Model 保存状态。

`UndoCounterModel.cs`：

```csharp
using PMR;
using PMR_Model;

[RegisterModel(FrameworkType.Main)]
public sealed class UndoCounterModel : PMR_BaseModel
{
    public int Coins;
}
```

`UndoCounterSystem.cs`：

```csharp
using PMR;

[RegisterSystem(FrameworkType.Main)]
public sealed class UndoCounterSystem : PMR_BaseSystem
{
    public bool TryAdjust(long delta)
    {
        var model = GetLocalModel<UndoCounterModel>();
        if (model == null) return false;
        long next = (long)model.Coins + delta;
        if (next < 0 || next > int.MaxValue) return false;
        model.Coins = (int)next;
        return true;
    }
}
```

`AdjustUndoCounterCommand.cs`：

```csharp
using PMR;
using PMR_Command;

[RegisterCLICommand(typeof(UndoCounterSystem), "undo_counter", "<变化量>")]
public sealed class AdjustUndoCounterCommand : PMR_BaseCommand<int>, ICommandStatus
{
    public bool LastSucceeded { get; private set; }

    public override void Execute(int amount)
    {
        LastSucceeded = false;
        var host = Owner as UndoCounterSystem;
        var target = MainFrameWork.GetModel<UndoCounterModel>();
        if (host == null || target == null || !host.TryAdjust(amount)) return;

        long delta = amount;
        RegisterUndo(() =>
            ReferenceEquals(MainFrameWork.GetModel<UndoCounterModel>(), target)
            && host.TryAdjust(-delta));
        LastSucceeded = true;
    }
}
```

在框架就绪后，从业务代码执行下面片段：

```csharp
var system = MainFrameWork.GetSystem<UndoCounterSystem>();
if (system == null || !system.IsInitialized)
    throw new System.InvalidOperationException("UndoCounterSystem 尚未就绪。");

system.ExecuteCommand<AdjustUndoCounterCommand, int>(10); // Coins = 10
system.ExecuteCommand<AdjustUndoCounterCommand, int>(20); // Coins = 30
var first = system.UndoCommand();                       // Succeeded，Coins = 10
var second = system.UndoCommand();                      // Succeeded，Coins = 0
```

也可进入 Play Mode，在同一个 CLI 通道依次执行 `/gm -1`、`/undo_counter 10`、`/undo_counter 20`、`/undo`、`/undo`，或在 System Panel 执行并点击顶部“撤销上一条”。这三种入口分别使用其所属通道的历史。

`delta`、`host`、`target` 是每次调用的局部变量，所以两次执行分别保存 10 和 20。Command 实例会复用，撤销回调不要读取会被后续执行覆盖的实例字段。列表、字典等可变业务数据需要自行复制所需内容；框架不会克隆 Command 或深拷贝业务对象。此例用 `long` 计算反向变化，避免对 `int.MinValue` 直接取负溢出。

## 凭据与历史的统一规则

普通基类在执行期间调用 `RegisterUndo(Func<bool>)`；类型化 CLI 基类可调用 `RegisterUndo(host => ...)`。回调返回 true 才算撤销成功；返回 false 或抛异常时保留记录供重试。通常在业务修改成功后登记回调，并保存准确的目标、实际变化量或旧值。一次执行多次登记时，后一次会替换前一次；多步恢复应组合在一个回调中。

| 执行来源 | 对应撤销入口 | 历史范围 |
| --- | --- | --- |
| `system.ExecuteCommand` / `ExecuteCommandAsync` | 同一宿主的 `UndoCommand()` | 该 System 最近 5 条成功、非只读且有撤销凭据的执行 |
| 默认运行时 `cli.Dispatch` | 同一核心默认通道的 `Undo()` 或 `/undo` | 默认通道最近 5 条成功、非只读且有撤销凭据的执行 |
| 独立 `PMR_CliSession` | 同一会话的 `Undo()` 或 `/undo` | 该会话最近 5 条成功、非只读且有撤销凭据的执行 |
| System Panel、Editor CLI、CLI AI 桥 | 顶部“撤销上一条”或 Editor CLI `/undo` | 共享编辑器会话最近 5 条成功、非只读且有撤销凭据的执行 |

- 只能撤销最新记录。`UndoCommand<T>()` 还要求最新记录的类型匹配 T，不会跳过其他命令。
- 只有执行成功、非只读并登记了 `RegisterUndo(...)` 的操作才进入历史。没有凭据的执行不入栈、不占容量，也不改变下一次撤销的目标；失败和只读执行同样不影响已有记录。
- 查询命令覆盖 `public override bool IsReadOnly => true;`，不进入修改历史；只读命令不能登记撤销回调。该标记是业务声明，框架不会自动阻止它修改 Model。
- `void Execute` 正常返回只表示已调用。需要表达业务拒绝时，实现 `PMR_Command.ICommandStatus.LastSucceeded`，并在每次开始时重置它；CLI 类型化基类从 bool 结果设置该状态。
- 执行失败、业务拒绝、取消和失效的异步结果不入成功历史，登记过的凭据会释放；框架不会自动补偿已发生的部分业务修改。
- 宿主失效、未初始化或原命令注销后，旧凭据不可继续使用；即使同一个实例重新注册，也不会恢复旧凭据。
- 成功撤销只消费一次凭据。历史淘汰、重置和释放只丢弃回调，不反向修改业务状态。不同通道之间没有全局撤销顺序；业务仍须检查目标轮次和恢复条件。

System 的 `UndoCommand()` 返回 `CommandUndoResult`：`Succeeded`、`Empty`、`Unsupported` 或 `Rejected`。其中 `Unsupported` 是历史项缺少凭据的防御性分支；正常无凭据执行不会入栈。撤销回调异常向业务调用方传播，CLI 会转换为 `UNDO_FAILED`；记录仍保留。

## 异步与执行入口

异步 Command 实现 `PMR_Command.IAsyncCommand.Completion`，通过 `await system.ExecuteCommandAsync<TCommand, TParameter>(parameter)` 执行。同步 `ExecuteCommand` 会在操作开始前拒绝异步命令。完整写法见[异步命令与执行结果](异步命令与执行结果)。

不要直接调用托管 Command 的原始 `Execute`：这会绕过统一执行边界，`RegisterUndo` 也会因不在受管理执行中而抛异常。自定义执行通道可以使用 `CommandExecutor`，但需要自己持有 `CommandHistory<TContext>`、转移一次执行凭据并管理释放；普通业务优先使用 System 的现成入口。

同一宿主的 System 执行通道在执行或撤销时拒绝重入。同一个 Command 在不同通道间仍共享忙碌保护，不能靠另开会话并发执行同一实例。

## 面板配置与源码

`CommandAlias` / `CommandTag` 设置面板名称与分类；`CommandParameter` 暴露可写实例字段；`HideCommandInPanel` 隐藏面板卡片。参数输入和 CLI 文本转换是不同入口，具体见[会话与自定义参数](会话输出与自定义参数)。

源码相对于框架根目录：`Base/Commands/PMR_BaseCommand.cs`、`Base/Systems/PMR_BaseSystem.cs`、`Core/Commands/CommandExecutor.cs`、`CommandExecution.cs`、`CommandHistory.cs`、`CommandUndoAction.cs`，以及 `Interfaces/ICommand.cs`、`ICommandStatus.cs`、`IAsyncCommand.cs`。
