# PMR_GameObjectPool：GameObject 对象池

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

反复借出和归还同一种预制体实例，适合短时间内频繁出现、消失的场景对象。

## 基本使用

`prefab` 和 `parent` 由使用方通过 Inspector 提供：

```csharp
using PMR;

var pool = new PMR_GameObjectPool(prefab, parent,
    prewarmCount: 8, maxSize: 32);
var instance = pool.Get();
pool.Return(instance);
```

## 常用操作

| 操作 | 作用 |
| --- | --- |
| `Get()` | 取得实例；优先复用空闲对象 |
| `Get(position, rotation, newParent)` | 取得实例并设置位置、旋转和父节点 |
| `Return(instance)` | 停用实例，放回池的父节点 |
| `Prewarm(count)` / `Clear()` | 预创建实例 / 销毁空闲实例 |

`maxSize` 限制归还时保留的空闲实例数；超出时销毁该实例。`Count` 表示空闲数量。

借用方负责重置业务状态、清理订阅，并保证每个实例只归还一次。新创建实例的激活状态受原预制体影响，按需明确设置；清空池不会销毁仍借出的实例。
