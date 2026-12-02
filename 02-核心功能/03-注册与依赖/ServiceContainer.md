# ServiceContainer：服务与依赖

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用来做什么

`PMR_ServiceContainer` 按服务类型保存实例或创建方式，让功能通过约定的接口取得依赖。适合共享普通 C# 服务，或把一个 System 暴露为业务服务接口。

## 从哪里取得

| 入口 | 范围 |
| --- | --- |
| `MainFrameWork.Current.Services` | 全局服务容器 |
| `scene.Services` | 该场景入口的服务容器 |
| `MainFrameWork.Resolve<T>()` / `TryResolve<T>()` | 便捷查询全局服务 |

Scene 容器可以读取自己的服务，并在缺少本地登记时查询全局父容器。全局容器不会反向查询场景。

## 常用操作

| API | 用途 |
| --- | --- |
| `RegisterInstance<T>(instance)` | 登记已有实例 |
| `RegisterSingleton<T>(factory)` | 登记时创建一次，之后复用 |
| `RegisterTransient<T>(factory)` | 每次查询创建新实例 |
| `TryResolve<T>(out service)` | 按服务类型取得依赖 |
| `Inject(target)` | 使用预先登记的注入规则为对象赋值 |
| `Clear()` | 清空服务登记 |

例如服务通过项目自定义的 `IClock` 接口提供能力：

```csharp
services.RegisterInstance<IClock>(clock);
bool found = services.TryResolve(out IClock currentClock);
```

## 为 System 注入依赖

启动前，通过 `PMR_RuntimeRegistry.RegisterInjector<T>` 登记赋值方法；框架初始化对应 System 时使用它：

```csharp
PMR_RuntimeRegistry.RegisterInjector<MySystem>((target, services) =>
{
    if (services.TryResolve(out IClock clock))
        target.SetClock(clock);
});
```

`MySystem`、`IClock` 和 `SetClock` 均为项目自己的类型或方法。需要把 System 绑定为接口服务时，使用 `RegisterSystemBinding<T>`。

## 使用注意

- 使用哪个类型登记，就用哪个服务类型查询；需要接口依赖时明确按接口登记。
- `[PMR_Inject]` 本身不替代运行时注入规则，应显式登记赋值方法。
- `Clear()` 只清登记，不替普通服务调用 `Dispose()`；外部资源由明确的持有者释放。
