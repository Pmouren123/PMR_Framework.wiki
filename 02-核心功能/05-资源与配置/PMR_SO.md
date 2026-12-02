# PMR_SO：资源基类

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用于什么

`PMR_SO` 是框架提供的 `ScriptableObject` 公共基类，用于定义可保存在 Project 中的资源数据。

适合由 Inspector 编辑的配置资源。它与保存运行状态的 [Model](../02-业务与状态/Model) 是不同的使用方式。

## 如何使用

```csharp
using PMR;
using UnityEngine;

[CreateAssetMenu(menuName = "Demo/Settings")]
public sealed class DemoSettings : PMR_SO
{
    public int InitialValue = 10;
}
```

通过创建菜单生成资源，再在使用方的 Inspector 中显式引用。

## 完成配置资源到 System 的接线

上面的 `DemoSettings.cs` 放在项目业务目录。接着另存 `ConfiguredCounterModel.cs` 和 `ConfiguredCounterSystem.cs`：

```csharp
using PMR;
using PMR_Model;

[RegisterModel(FrameworkType.Main)]
public sealed class ConfiguredCounterModel : PMR_BaseModel
{
    public int Value;
}
```

```csharp
using PMR;
using UnityEngine;

[RegisterSystem(FrameworkType.Main)]
public sealed class ConfiguredCounterSystem : PMR_BaseSystem
{
    [SerializeField] private DemoSettings settings;

    protected override void OnInitSystem()
    {
        if (settings == null)
        {
            Debug.LogError("请先为 ConfiguredCounterSystem 指定 DemoSettings。", this);
            return;
        }

        var model = GetLocalModel<ConfiguredCounterModel>();
        if (model == null)
        {
            Debug.LogError("当前 System 归属内缺少 ConfiguredCounterModel。", this);
            return;
        }

        model.Value = settings.InitialValue;
    }
}
```

在 Unity 中完成以下步骤：

1. 等脚本编译完成，执行 Project 窗口的 `Create > Demo > Settings`，保存配置资源，设置 `Initial Value`。
2. 在启动场景创建 `MainFrameWork`。
3. 在它下面创建子 GameObject，添加 `ConfiguredCounterSystem` 组件，把配置资源拖到 `Settings` 字段。
4. 保存资源和场景，进入 Play Mode，在 Model Panel 中查看 `ConfiguredCounterModel.Value`，应等于资源中的初始值。

预放组件让框架接管已经配置好的实例。若只写注册特性却没有放置组件，框架补建的 System 没有这个 Inspector 引用，会输出本例的缺失配置错误。资源名和类型名不会触发自动查找或注入。

`GetLocalModel` 只查询当前 System 绑定的归属，不创建或初始化 Model。本例的 System、Model 都注册为 Main，因此取得 Global 状态；若改为场景功能，两者需使用匹配的 Scene Key。框架装配时先初始化 Model，再调用 System 的 `OnInitSystem`。手动处理尚未初始化的已有对象时，使用相应入口的 `InitializeModel<T>()` / `InitializeSystem<T>()`；`Call/Query` 只接受已就绪的 System。

## 配置与状态如何划分

| 内容 | 放置位置 | 生命周期 |
| --- | --- | --- |
| 初始数值、资源引用、设计参数 | `PMR_SO` 派生资源 | 保存为 Project 资产，由 Inspector 编辑 |
| 当前数量、当前回合、临时结果 | Model | 跟随 Global 或 Scene 归属创建和释放 |
| 读取配置、初始化状态、应用规则 | System / Command | 由框架管理业务对象 |

本例只把 `InitialValue` 复制到 Model，后续业务修改 `model.Value`。直接修改配置资源的字段会影响引用同一资源的其他使用方；不要把它当作每个场景或玩家独立的运行状态。需要落盘的运行数据应显式接入存储能力，不会因为继承 `PMR_SO` 而自动保存。

`PMR_SO` 本身不增加自动注册、加载或保存功能；资源使用方式遵循 Unity 的 `ScriptableObject` 规则。

源码：`Core/Infrastructure/PMR_SO.cs`、`Base/Systems/PMR_BaseSystem.cs`、`Core/Runtime/PMR_Framework.cs`。
