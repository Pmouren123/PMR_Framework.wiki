# MainFrameWork：全局入口

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用于什么

建立应用的全局运行环境，管理跨场景保留的 System、Model、服务和 CLI。项目启动时需要一个全局入口。

## 如何使用

1. 在启动场景执行 `GameObject > PMR_Framework > MainFrameWork`。
2. 为全局 System、Model 添加 `FrameworkType.Main` 注册声明。
3. 在框架就绪后，通过入口查询并使用对象。

```csharp
var system = MainFrameWork.GetSystem<Demo.CounterSystem>();
var model = MainFrameWork.GetModel<Demo.CounterModel>();
```

示例类型见 [接入指南](../../01-快速开始/接入指南)。

## 常用功能

| 功能 | 使用方式 |
| --- | --- |
| 取得当前入口 | `MainFrameWork.Current` |
| 判断同步就绪 | 当前入口的 `IsReady`，或订阅实例事件 `Ready` |
| 查询全局对象 | `GetSystem`、`TryGetSystem`、`HasSystem`，Model 同理 |
| 显式初始化全局现有对象 | `InitializeSystem<T>()` / `InitializeModel<T>()` |
| 同步调用全局 System | `Call<TSystem>` / `TryCall<TSystem>`；返回业务结果用 `Query` / `TryQuery` |
| 创建未自动注册对象 | `CreateSystem` / `TryCreateSystem`、`CreateModel` / `TryCreateModel` |
| 移除全局 Model | `DestroyModel<T>()` |
| 取得服务容器、CLI | 当前入口的 `Services`、`CLI` |
| 结束框架运行 | 当前入口的 `Shutdown()` |

`Get` / `TryGet` / `Has` 只查询，找不到不会自动创建。带自动注册声明的类型通常直接查询，不再重复创建。

例如 `MainFrameWork.Query((Demo.CounterSystem system) => system.CurrentValue)` 会通过调度器定位已完成同步初始化的现有 Global System，再读取业务结果。对象不可用时 `Query` 抛异常；`TryQuery` 返回 false，业务异常仍传播。完整示例和场景版本见 [System 业务调用](../02-业务与状态/System业务调用)。

## 就绪与关闭

订阅 `Ready` 前先检查 `IsReady`，避免错过已经发生的通知。所有同步装配成功后 `IsInitialized` 才为 true，随后在 `Start` 发出 `Ready`。启动失败会回滚，不发出就绪通知。`Ready` 不等待所有异步工作；异步初始化进度通过当前入口的 `Scheduler.IsAsyncInitializing` / `AsyncInitProgress` 查看，System 与 Model 管理器均为内部实现。

入口跨场景保留，全局保留一个即可。关闭时释放托管对象；System 自身的订阅和资源放在 `OnDisposeSystem` 中收尾。初始化失败也会调用释放钩子；关闭时单个清理步骤报错不会阻止剩余清理，结束后通过 `AggregateException` 报告，见 [初始化与清理失败边界](初始化顺序与就绪#初始化或清理失败时)。

共享调度器、Unity 通知桥接和帧更新资格见 [调度器与生命周期](调度器与生命周期)。
