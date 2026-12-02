# PMR_Singleton：普通对象单例

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

为普通 C# 类提供统一实例入口。适合不需要 MonoBehaviour、由使用方独立管理的辅助对象。

## 基本使用

```csharp
using PMR_Base;

public sealed class LocalHelper : PMR_Singleton<LocalHelper>
{
    public LocalHelper() { }
}
```

通过 `LocalHelper.Instance` 获取同一实例，首次访问时创建。类型需要公开无参构造函数。

## 常用操作

| 操作 | 作用 |
| --- | --- |
| `Instance` | 获取或创建实例 |
| `DestroyInstance()` | 清除当前实例；实现 `IDisposable` 时同时调用 `Dispose` |

清除后再次访问会创建新实例。此类单例不自动获得 PMR System 的场景归属、更新和释放流程；已交给框架管理的业务功能直接查询 System 或 Model 即可。
