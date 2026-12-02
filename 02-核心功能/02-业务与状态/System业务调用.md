# System 业务调用

[首页](../../Home) · [本组目录](README) · [System](System)

直接调用现有 System 的业务方法，可以使用 `MainFrameWork.Call` / `Query`，或明确选定的 `ScenesFramework` 上的同名方法。它们通过共享调度器定位已完成同步初始化的现有目标，在指定归属中同步执行回调，不触发初始化或创建。

Global 与多个场景并存时的查询边界，见[场景归属与查询图](../../07-框架架构图/02-场景归属与查询)。

## 全局调用

以下片段使用 [接入指南](../../01-快速开始/接入指南) 中的 `Demo.CounterSystem`，放在框架就绪后的业务方法内：

```csharp
using Demo;
using PMR;

// 无返回值的业务调用。
MainFrameWork.Call<CounterSystem>(system => { system.TryAdjust(10); });

// 有返回值时使用 Query；此处读取状态。
int value = MainFrameWork.Query((CounterSystem system) => system.CurrentValue);

// 同样可取得业务方法自己的返回值。
bool accepted = MainFrameWork.Query((CounterSystem system) => system.TryAdjust(5));
```

`Query` 仅表示回调返回结果，不强制只读，也不会自动记录撤销。需要执行和撤销历史时，通过宿主的 `ExecuteCommand` / `ExecuteCommandAsync` 调用 [Command](../04-命令与CLI/Command)。

## 对象可能不存在时

```csharp
bool invoked = MainFrameWork.TryCall<CounterSystem>(
    system => { system.TryAdjust(10); });

bool resolved = MainFrameWork.TryQuery(
    (CounterSystem system) => system.TryAdjust(5), out bool accepted);

if (resolved && !accepted)
{
    // 已调度并完成回调，但业务拒绝这次调整。
}
```

`TryCall` 的 true 说明已完成回调；`TryQuery` 的 true 说明已得到回调结果。它们不能代替业务成功状态。框架或目标不可用时返回 false，`TryQuery` 同时将结果置为 `default`；`Call` / `Query` 对这种情况抛 `InvalidOperationException`。

四个 API 都拒绝 null 回调并抛出 `ArgumentNullException`。业务回调抛出的异常原样传播，Try 形式不会将异常转换为 false。

## 显式初始化已有对象

自动装配通常已经完成同步初始化。若业务明确安排了延后初始化，先从对应入口主动请求：

```csharp
bool ready = MainFrameWork.InitializeSystem<CounterSystem>();
if (ready)
{
    MainFrameWork.Call<CounterSystem>(system => { system.TryAdjust(10); });
}
```

`InitializeSystem<T>()` / `InitializeModel<T>()` 只处理同归属现有对象，不创建或转移实例。全局入口尚未完成同步启动、目标缺失或初始化尚在进行时返回 false；已经就绪的对象返回 true，不重复执行钩子。不要在首次 Global `OnInitSystem` 中用它提前初始化其他启动依赖。初始化异常按 [失败处理规则](../01-入口与生命周期/初始化顺序与就绪#初始化或清理失败时) 传播。场景使用明确入口的 `owner.InitializeSystem<T>()` / `owner.InitializeModel<T>()`，还要求该场景入口已进入。

## 场景调用

场景版本从调用它的入口实例取得 `FrameworkKey`，不根据 Unity 当前活动场景或 `ScenesFramework.Current` 选择目标。例如保存下列业务 System：

```csharp
using PMR;

[RegisterSystem(FrameworkType.Scene, "Battle")]
public sealed class BattleSystem : PMR_BaseSystem
{
    public int Round { get; private set; } = 1;
    public void AdvanceRound() => Round++;
}
```

在包含 `FrameworkKey = Battle` 的场景中，持有该入口引用并等待其进入后调用：

```csharp
// owner 是已明确选定、IsEntered 为 true 的 ScenesFramework。
owner.Call<BattleSystem>(system => system.AdvanceRound());
int round = owner.Query((BattleSystem system) => system.Round);
```

场景入口未进入、全局框架不可用或同归属目标缺失时，Try 形式返回 false。同归属对象尚未完成同步初始化时，也不会执行业务回调。需要主动初始化已有实例时，先调用 `owner.InitializeSystem<TSystem>()`；初始化完成后再发起业务调用。

## 选择入口与作用域

| 入口 | 适用情况 | 初始化与归属 |
| --- | --- | --- |
| `GetSystem<T>()` / `TryGetSystem` / `HasSystem` | 需要持有实例或判断是否登记 | 只查询，不初始化或创建 |
| `InitializeSystem<T>()` / `InitializeModel<T>()` | 显式初始化同归属现有对象 | 不补建、不跨归属，不重复初始化已就绪对象 |
| `Call` / `TryCall` | 同步调用已就绪 System，无返回值 | 校验目标，建立指定归属的上下文，不初始化 |
| `Query` / `TryQuery` | 同步取得业务回调结果 | 与 Call 使用相同定位和上下文规则 |
| `ExecuteCommand` / `ExecuteCommandAsync` | 执行独立操作并接入撤销历史 | 通过宿主托管的 Command 执行 |

全局入口只定位 Global，场景入口只定位本实例的 Scene 归属，不自动补建或回退。回调内临时设置 `PMR_RuntimeContext` 的 Scope、SceneName 与 Services，退出后恢复先前上下文；这是一段同步调用范围，不作为跨 `await` 的上下文传递机制。异步操作使用明确的异步业务入口或托管异步 Command。

在 System 内，受保护的 `GetLocalSystem<T>()` / `GetLocalModel<T>()` 固定查询当前 System 注册时绑定的归属，包含其释放期间。需要跨归属访问时，明确指定全局入口或目标场景入口。

源码：`Core/Runtime/PMR_Framework.cs`、`Core/Runtime/PMR_SceneRuntime.cs`、`Core/Runtime/PMR_RuntimeScheduler.cs`、`Core/Runtime/PMR_RuntimeContext.cs`、`Base/Systems/PMR_BaseSystem.cs`。
