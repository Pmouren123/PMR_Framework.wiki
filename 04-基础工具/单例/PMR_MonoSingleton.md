# PMR_MonoSingleton：组件单例

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

为需要挂载在 GameObject 上的独立辅助组件提供单例入口，可选择跨场景保留。

## 基本使用

```csharp
using PMR_Base;

public sealed class LocalComponent : PMR_MonoSingleton<LocalComponent>
{
}
```

需要 Inspector 配置时先放置组件并接线，通过 `LocalComponent.Instance` 获取。找不到组件时，`Instance` 会创建一个默认配置的新对象。

## 常用设置与操作

| 设置或操作 | 作用 |
| --- | --- |
| `IsDontDestroyOnLoad` | 控制是否跨场景保留 |
| `Instance` | 获取或创建单例组件 |
| `TryGetExistingInstance(out instance)` | 只取得已缓存实例，不自动创建 |

重复实例会保留已有对象并销毁重复对象。重写 `Awake`、`OnDestroy` 等生命周期时保留基类调用；有重要资源配置时避免依赖自动创建的空配置对象。

PMR 已有全局入口，普通业务 System 直接交给框架管理，无需再继承组件单例。
