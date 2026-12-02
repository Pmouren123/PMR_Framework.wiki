# Model：运行状态

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用来做什么

Model 保存功能的当前状态，例如计数、进度和运行参数。它是普通 C# 对象，不挂到 GameObject 上；流程由 System 组织，操作由 System 或 Command 完成。

## 如何使用

继承 `PMR_Model.PMR_BaseModel`，声明归属，保留公开无参构造函数：

```csharp
using PMR;
using PMR_Model;

[RegisterModel(FrameworkType.Main)]
[ModelAlias("计数状态")]
[ModelTag("示例", "计数")]
public sealed class CounterModel : PMR_BaseModel
{
    public int Value;
}
```

## 注册与面板标签

| 配置 | 参数与作用 |
| --- | --- |
| `RegisterModel(FrameworkType.Main)` | 声明由全局入口装配和管理的状态 |
| `RegisterModel(FrameworkType.Scene, "Battle")` | 声明由 `FrameworkKey` 为 `Battle` 的场景入口装配和管理；此 Key 不一定是 Unity 场景名 |
| `ModelAlias("计数状态")` | 将 Model Panel 中的条目显示为“计数状态”；查询代码仍使用 `CounterModel` 类型 |
| `ModelTag("示例", "计数")` | 在所属归属分组下创建 `示例 → 计数` 两层面板目录，参数顺序就是由外到内的层级 |

该示例装配后的面板位置为：

```text
Global
└─ 示例
   └─ 计数
      └─ 计数状态
```

Alias、Tag 用于面板显示与搜索，不会创建 Model、改变归属或自动保存数据。没有 Alias 时默认显示类型名，没有 Tag 时直接放在所属分组下；本类未配置时还会查找基类配置。一个类只写一个 `ModelTag`，多个参数表示一条多级目录路径。

注册特性不继承，具体子类需要单独声明或显式注册。Alias、Tag 可以继承，并分别解析；子类 Tag 覆盖整条基类路径。完整规则见 [注册特性与面板标签](注册特性与面板标签)。

## 常用操作

| API | 用途 |
| --- | --- |
| `MainFrameWork.GetModel<T>()` | 查询全局 Model，找不到返回空 |
| `scene.GetModel<T>()` | 查询该场景入口管理的 Model |
| `TryGetModel<T>(out model)` / `HasModel<T>()` | 尝试获取或检查是否存在 |
| `InitializeModel<T>()` | 初始化查到的已有实例 |
| `CreateModel<T>()` / `TryCreateModel<T>()` | 显式创建没有自动注册声明的类型 |
| `DestroyModel<T>()` | 从对应入口销毁它管理的 Model |

可重写 `OnInitModel()` 设置初始值，重写 `OnDisposeModel()` 清理自有资源；调用时机交给框架。全局入口持有唯一的内部 `PMR_ModelMgr`，并与 System 管理器共用 `PMR_RuntimeScheduler`。管理器维护身份与查询，调度器经内部生命周期接口执行初始化和释放；业务不直接调用这些内部接口。

`OnInitModel` 中途抛异常时，框架也会调用 `OnDisposeModel`，清理已经取得的资源并清空 Data。因此释放钩子应允许字段尚未赋值。新注册 Model 初始化失败后会移除其映射；已托管、明确延后初始化的实例失败后可通过所属入口显式重试初始化，框架不自动重试。完整回滚与异常规则见 [初始化或清理失败时](../01-入口与生命周期/初始化顺序与就绪#初始化或清理失败时)。

在 System 内使用受保护的 `GetLocalModel<T>()`，查询范围固定为该 System 注册时绑定的归属，释放钩子中也保持这个规则。场景 System 需要全局状态时显式使用 `MainFrameWork.GetModel<T>()`，需要另一个场景状态时使用那个 `ScenesFramework` 的 API。

## 临时键值数据

除了明确的字段和属性，Model 还提供一组运行时键值数据：

```csharp
model.Set("source", "console");
string source = model.Get("source", "unknown");
model.Remove("source");
```

还可使用 `TryGet<T>`、`Has`、`ClearData`，读取类型应与写入类型一致。

## 使用注意

- Global 与 Scene 查询互不回退；场景退出后重新查询对应实例，避免继续使用旧引用。
- 带注册特性的 Model 自动创建，直接 `Get` 即可；直接 `new` 的 Model 不受框架管理。
- 字段、属性和键值数据都是当前运行状态，不会自动保存到磁盘。
