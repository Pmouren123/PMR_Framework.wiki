# ScenesFramework：场景入口

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用于什么

管理只属于某个场景的 System、Model 和服务。适合场景内流程、临时状态及切换场景时需要清理的功能。

## 如何使用

1. 在目标场景执行 `GameObject > PMR_Framework > ScenesFramework`。
2. 配置 `Framework Key`；留空时使用 Unity 场景名称。
3. 将场景类型声明为对应归属，例如 `[RegisterModel(FrameworkType.Scene, "SampleScene")]`。
4. 等待场景入口进入，再通过该入口查询对象。

| 功能 | 使用方式 |
| --- | --- |
| 判断场景运行环境是否建立 | `IsEntered` |
| 监听进入、退出 | `Entered`、`Exited` |
| 查询场景对象 | `GetSystem<T>()`、`GetModel<T>()`，以及对应 TryGet / Has |
| 显式初始化本场景现有对象 | `InitializeSystem<T>()` / `InitializeModel<T>()` |
| 同步调用本场景 System | `Call` / `TryCall`、`Query` / `TryQuery` |
| 创建未自动注册对象 | `CreateSystem<T>()`、`CreateModel<T>()`，以及对应 TryCreate |
| 取得场景服务 | `Services` |
| 手动退出、进入运行环境 | `Exit()`、`Enter()` |
| 查找加载中的场景入口 | `ScenesFramework.GetSceneFrameworks()` |

同类型对象可以分别属于 Global 和 Scene。通过场景入口查询只查本场景，通过全局入口查询只查 Global，彼此不回退。

调用业务方法可用 `owner.Call<TSystem>(system => ...)`，取得返回值可用 `owner.Query((TSystem system) => ...)`。它们只调用该入口 `FrameworkKey` 下已完成同步初始化的现有目标，不会初始化、补建或转到其他场景。Try 形式只表示能否调度，业务异常仍传播，见 [System 业务调用](../02-业务与状态/System业务调用)。

## 一个可照做的场景状态示例

先按 [接入指南](../../01-快速开始/接入指南) 在启动场景创建全局入口。在业务场景 `BattleScene` 中创建一个 `ScenesFramework`，将 Inspector 的 `Framework Key` 设置为 `Battle`，保留 `Initialize Systems On Enter` 开启。Key 是 PMR 对象归属标识，可以与 Unity 场景名不同。

将下面代码保存为业务目录中的 `BattleStateModel.cs`：

```csharp
using PMR;
using PMR_Model;

[RegisterModel(FrameworkType.Scene, "Battle")]
public sealed class BattleStateModel : PMR_BaseModel
{
    public int Round = 1;
}
```

再保存 `BattleSceneReader.cs`，挂到 `BattleScene` 中的 GameObject，把本场景的 `ScenesFramework` 拖到 `owner`：

```csharp
using PMR;
using UnityEngine;

public sealed class BattleSceneReader : MonoBehaviour
{
    [SerializeField] private ScenesFramework owner;

    private void OnEnable()
    {
        if (owner == null) return;
        owner.Entered += HandleEntered;
        owner.Exited += HandleExited;
        if (owner.IsEntered) HandleEntered(owner);
    }

    private void OnDisable()
    {
        if (owner == null) return;
        owner.Entered -= HandleEntered;
        owner.Exited -= HandleExited;
    }

    private void HandleEntered(PMR_SceneRuntime runtime)
    {
        var state = owner.GetModel<BattleStateModel>();
        if (state == null)
        {
            Debug.LogError("Battle Model 未装配，请检查 Framework Key。", this);
            return;
        }
        Debug.Log($"场景={owner.Scene.name}，归属={owner.FrameworkKey}，回合={state.Round}", this);
    }

    private void HandleExited(PMR_SceneRuntime runtime)
    {
        // 这里清空本组件缓存的场景业务引用；重新进入后重新 Get。
        Debug.Log("Battle 归属已退出。", this);
    }
}
```

从含全局入口的启动场景加载 `BattleScene`，应打印 `归属=Battle，回合=1`；Model Panel 应在对应 Scene 分组看到状态。单独从业务场景启动时，也要提供一个有效全局入口；场景入口不会替你创建它。

场景 System 使用相同的 `[RegisterSystem(FrameworkType.Scene, "Battle")]`。需要 Prefab 或场景对象引用时，启动前放好组件并完成 Inspector 配置。`Entered` 回调参数类型是 `PMR_SceneRuntime`，不是 `ScenesFramework`。

## 场景加载

加载场景使用全局入口提供的场景 API：

| API | 用途 |
| --- | --- |
| `MainFrameWork.LoadScene(name)` | 同步切换 |
| `MainFrameWork.LoadSceneAsync(name, ...)` | 异步切换，可传进度和完成回调 |
| `MainFrameWork.AddScene(name, ...)` | 叠加异步加载 |
| `MainFrameWork.UnloadScene(name)` / `RemoveScene(name)` | 发起卸载 |

场景需加入构建配置。加载完成不代表场景业务全部就绪，仍需检查 `IsEntered` 或对应业务信号。

## 注意事项

每个 Unity Scene 接受一个入口；叠加场景可以各有入口，并存入口的 Key 必须唯一。注册与作用域查询要使用相同 Key。

需要明确场景时，优先通过 Inspector 持有入口引用；`ScenesFramework.Current` 不保证属于 Unity 当前活动场景。场景退出释放该场景的托管对象，Global 对象继续保留。

`Exit()` 退出 PMR 场景归属，不会卸载 Unity 场景；需要卸载时使用场景加载 API。再次 `Enter()` 会重新装配该归属，不能继续把旧 Model 当作当前状态。

`Entered` 在同步装配完成后发出，不等待场景业务自己的异步资源加载。更完整的顺序见 [初始化顺序与就绪](初始化顺序与就绪)。源码：`Core/Runtime/PMR_SceneRuntime.cs`、`Core/Runtime/PMR_Framework.cs`。

进入过程中失败会回滚该归属的 System、Model、服务和框架自动创建的对象，并移除入口登记；Global 与其他场景继续保留。`Exit()` 中某个释放钩子失败后仍会继续剩余清理，完成后通过 `AggregateException` 报告原始异常。释放钩子也可能用于初始化中途失败的对象，应允许字段未赋值，见 [初始化或清理失败时](初始化顺序与就绪#初始化或清理失败时)。
