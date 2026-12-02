# System：业务系统

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用来做什么

System 是一个功能的业务入口，负责组织流程、获取依赖和持有 Command。需要每帧运行的功能，也由 System 接收框架更新。业务状态放在 Model 中。

## 如何使用

继承 `PMR_BaseSystem`，使用注册特性声明归属：

```csharp
using PMR;

[RegisterSystem(FrameworkType.Main)]
[SystemAlias("计数系统")]
[SystemTag("示例", "计数")]
public sealed class CounterSystem : PMR_BaseSystem
{
    protected override void OnInitSystem() { /* 获取依赖、订阅事件 */ }
    protected override void OnDisposeSystem() { /* 取消订阅、释放资源 */ }
}
```

## 注册与面板标签

示例中的三个特性分别控制归属、名称和目录：

| 配置 | 参数与作用 |
| --- | --- |
| `RegisterSystem(FrameworkType.Main)` | 声明由全局入口装配和管理，跨场景保留 |
| `RegisterSystem(FrameworkType.Scene, "Battle")` | 声明由 `FrameworkKey` 为 `Battle` 的 `ScenesFramework` 装配和管理；此 Key 不一定是 Unity 场景名 |
| `SystemAlias("计数系统")` | 将 System Panel 中的条目显示为“计数系统”；查询代码仍使用 `CounterSystem` 类型 |
| `SystemTag("示例", "计数")` | 在所属归属分组下创建 `示例 → 计数` 两层面板目录，按参数顺序由外到内排列 |

该示例装配后的面板位置为：

```text
Global
└─ 示例
   └─ 计数
      └─ 计数系统
```

Alias、Tag 只影响调试面板显示与搜索，不会注册实例、改变归属或决定执行顺序。没有 Alias 时默认显示类型名，没有 Tag 时直接放在所属分组下；本类未配置时还会查找基类配置。一个类只写一个 `SystemTag`，多层目录通过多个参数表达，不表示多个并列标签。

注册特性不继承，具体子类需要单独声明或显式注册。Alias、Tag 可以继承，并分别解析；子类 Tag 覆盖整条基类路径。完整规则见 [注册特性与面板标签](注册特性与面板标签)。

## 查询与接入已有组件

框架就绪后，通过 `MainFrameWork.GetSystem<T>()` 查询全局 System，通过目标 `ScenesFramework.GetSystem<T>()` 查询场景 System。直接调用业务方法时，可以使用入口的 `Call` / `Query`；它们只调用已完成同步初始化的现有目标，并建立对应归属的调用上下文，见 [System 业务调用](System业务调用)。

需要 Inspector 资源引用时，预先放置并配置 System 组件。没有注册声明的现有组件，可用 `PMR_Framework.RegisterSystem(...)` 显式接入。

### 需要 Inspector 配置时如何放置

1. 为具体 System 声明 Main 或带 Key 的 Scene 注册特性。
2. 在进入 Play Mode 前把该 System 组件放进场景，完成 Prefab、配置资源和其他引用的接线。
3. Global System 放在 `MainFrameWork` 下，让全局入口的层级一起跨场景保留；Scene System 放在所属 Unity 场景中，并保证 Key 匹配该场景入口。
4. 由框架发现并登记预放组件。全局启动和场景进入会扫描已有 System，包括未激活对象；`PMR_SystemLifecycleBridge` 处理 Unity 通知。业务 System 不声明 Unity `Awake` / `Start` / `OnDestroy`，也不需要手工调用基类 Unity 消息。
5. 运行后通过对应入口 `GetSystem<T>()`，检查查询结果就是预放组件，并确认 Inspector 引用仍然正确。

只写注册特性、让框架自动创建时，创建的是一个使用字段默认值的新组件，不会自动实例化你另外保存的 Prefab，也不会为它查找并填入项目资源。配置接线示例见 [PMR_SO](../05-资源与配置/PMR_SO)。

同一归属不应放置多个同类型组件来期待随机选中其中一个。类型查询不能表达“我要第二个实例”，应拆分明确的业务类型或由一个 System 管理多个业务对象。

## 生命周期与更新

| 入口 | 适合做什么 |
| --- | --- |
| `OnInitSystem` | 准备运行状态、获取依赖、订阅事件 |
| `OnDisposeSystem` | 取消订阅、停止工作、归还资源 |
| `OnSceneRuntimeDestroying` | 处理所属场景即将退出 |
| `OnRegisterSystem` / `OnUnregisterSystem` | 补充处理注册与注销，场景退出和框架关闭也走注销路径 |
| `IUpdateSystem.OnSystemUpdate()` | 每帧更新 |
| `ILateUpdateSystem.OnSystemLateUpdate()` | 帧末更新 |
| `IFixedUpdateSystem.OnSystemFixedUpdate()` | 固定步长更新 |
| `IAsyncInitSystem.OnAsyncInit(...)` | 协程初始化 |

`Priority` 越小越早执行；相同优先级按注册顺序。需要框架排序时使用上述接口。

`PMR_Framework` 通过共享的 `PMR_RuntimeScheduler` 派发生命周期；`PMR_SystemMgr` 保存注册、顺序和查询数据。每次更新捕获实例及注册版本快照，只向存活、仍属于这次注册且 `IsInitialized` 为 true 的 System 派发对应接口。异步资源是否就绪仍由业务检查。

业务 System 通过这些 PMR 钩子和更新接口工作，不声明 Unity `Awake`、`Start`、`Update`、`LateUpdate`、`FixedUpdate`、`OnEnable`、`OnDisable` 或 `OnDestroy`。准备工作写入 `OnInitSystem`，资源清理写入 `OnDisposeSystem`。桥接组件无需业务继承或手工驱动。完整规则见 [调度器与生命周期](../01-入口与生命周期/调度器与生命周期)。

## 使用注意

- `Get` / `TryGet` 只查询已有实例，不会补建缺失 System；带注册特性的类型无需再 `CreateSystem`。
- 通用资源清理放在 `OnDisposeSystem`；初始化中途失败也会执行此钩子，必须允许字段尚未赋值。初始化中请求释放会延后到初始化退出时处理。释放钩子失败后仍会清理 Command；失败不会自动重试，详见 [失败处理](../01-入口与生命周期/初始化顺序与就绪#初始化或清理失败时)。
- 运行时增加 System 使用框架创建或注册 API；直接 `AddComponent` 不等于完整接入。停止 PMR 更新应显式注销，不能仅依靠 Unity 组件的 `enabled` 开关。
