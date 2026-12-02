# RuntimeRegistry：启动注册

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用来做什么

`PMR_RuntimeRegistry` 用代码声明框架启动时需要哪些类型，以及如何创建、绑定或注入依赖。适合需要集中 Bootstrap 配置的项目。

常规 System、Model、Command 可以直接使用各自的注册特性。需要代码配置时，再使用显式注册。

## 可以登记什么

| API | 用途 |
| --- | --- |
| `RegisterSystem<T>(...)` | 声明自动创建的 System、归属和优先级 |
| `RegisterModel<T>(...)` | 声明自动创建的 Model 和归属 |
| `RegisterCommand<TSystem, TCommand>()` | 把 Command 类型交给指定 System 托管 |
| `RegisterService(...)` | 声明服务工厂、生命周期和归属 |
| `RegisterSystemBinding<T>(...)` | 把 System 绑定到服务接口 |
| `RegisterInjector<T>(...)` | 登记依赖赋值规则 |
| `RegisterFlow<T>(...)` | 登记流程描述信息 |
| `RegisterModelFactory<T>(...)` | 提供额外的对象构造或状态复制规则 |

## 如何使用

在项目 Bootstrap 中、`MainFrameWork.Awake` 之前执行。例如：

```csharp
PMR_RuntimeRegistry.RegisterSystem<CounterSystem>();
PMR_RuntimeRegistry.RegisterModel<CounterModel>();
PMR_RuntimeRegistry.RegisterCommand<CounterSystem, AdjustCounterCommand>();
```

这些示例类型由项目定义。它们展示特性注册之外的另一种入口，同一功能应选择清晰的一条登记路径。

### 把登记代码放在哪里

没有注册特性的类型，可在独立的非泛型 Bootstrap 类中集中登记。下面两个脚本各自保存为同名 `.cs` 文件，放在业务运行时目录：

```csharp
using PMR;
using UnityEngine;

public static class GameBootstrap
{
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    private static void RegisterTypes()
    {
        PMR_RuntimeRegistry.RegisterSystem<ExplicitSystem>();
    }
}
```

```csharp
using UnityEngine;

// 此例使用显式启动登记，不再添加 RegisterSystem 特性。
public sealed class ExplicitSystem : PMR_BaseSystem
{
    protected override void OnInitSystem()
    {
        Debug.Log("ExplicitSystem 已由全局入口装配。");
    }
}
```

场景登记改为：

```csharp
PMR_RuntimeRegistry.RegisterSystem<ExplicitSystem>(
    scope: PMR_RegistrationScope.Scene,
    sceneKey: "Battle");
```

二选一，不能将上面两种归属登记都用于同一类型。场景版本等到 `FrameworkKey` 为 `Battle` 的入口进入后才装配。显式登记发生在全局入口 `Awake` 前；无需把静态 Bootstrap 挂到 GameObject。

当前注册表按 System 类型保存一项登记，同类型再次登记会覆盖其作用域、工厂等声明；它不会因此为一个类型创建多条独立场景配置。运行中补写注册声明也不等于重新装配已有入口。

带 `[RegisterSystem]` 的普通业务已经由特性启动器写入注册表，不需要再复制一套 Bootstrap。服务、Injector 与 SystemBinding 的完整例子见 [服务装配与流程元数据](服务装配与流程元数据)。

## 与实例注册有什么区别

RuntimeRegistry 声明“需要什么类型”；`PMR_Framework.RegisterSystem(...)` 等入口接入“已经存在的实例”。登记类型后仍需等到所属入口启动，才会建立对应运行对象。

## 登记后如何访问

| 入口 | 作用 |
| --- | --- |
| `GetSystem/GetModel`、`TryGetSystem/TryGetModel`、`HasSystem/HasModel` | 只查询现有对象或检查登记，不创建、不初始化 |
| `InitializeSystem<T>()` / `InitializeModel<T>()` | 显式初始化对应归属内的现有对象；缺失时返回 false，不补建对象 |
| `CreateSystem<T>()` / `CreateModel<T>()` | 按需显式创建未自动注册的对象；同归属已存在时失败。Scene System 的同步初始化遵循 `Initialize Systems On Enter`，Model 创建时初始化；自动装配的对象直接查询即可 |
| `Call/Query`、`TryCall/TryQuery` | 调用已完成同步初始化的 System，不代替初始化；业务异常原样传播 |

这些 API 由 `MainFrameWork` 操作 Global，由指定 `ScenesFramework` 实例操作本场景 `FrameworkKey`，查询不跨域回退。业务 System 内通过受保护的 `GetLocalSystem<T>()` / `GetLocalModel<T>()` 查询自己绑定的 owner；跨归属依赖显式选择入口。

自动注册类型通常在入口装配时完成初始化，使用方等待入口就绪后查询即可。`InitializeSystem/InitializeModel` 返回 true 表示现有目标已完成同步初始化；不会重复执行已完成的钩子，也不等待业务异步加载。更完整的调用约定见 [System 业务调用](../02-业务与状态/System业务调用)。

全局显式初始化入口要求 `MainFrameWork.Current.IsInitialized` 已为 true，不能在首次全局装配期间用它提前初始化其他依赖；场景显式初始化还要求目标入口已进入。注册声明、实例存在与初始化完成应分别判断。

面板 Alias、Tag 只控制名称和分类，不代替类型或实例注册。Tag 的多个参数表示从外到内的一条目录路径，具体示例与继承规则见 [注册特性与面板标签](../02-业务与状态/注册特性与面板标签)。

## 使用注意

- 自定义登记应在框架启动前完成，运行中追加类型不代表会立即补建对象。
- 场景注册 Key 与对应 `ScenesFramework.FrameworkKey` 保持一致。
- 普通 `PMR_BaseModel` 不需要额外 `RegisterModelFactory`；流程描述登记也不会自动执行对应业务流程。

源码：`Core/Registry/PMR_RuntimeRegistry.cs`、`AttributeRegistration/PMR_AttributeBootstrap.cs`、`Core/Runtime/PMR_Framework.cs`。
