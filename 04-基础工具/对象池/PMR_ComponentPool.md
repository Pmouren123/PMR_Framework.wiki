# PMR_ComponentPool：组件对象池

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

复用带指定 Component 的预制体，借出时直接得到组件，方便调用组件自己的方法。

## 基本使用

下面以预制体上的 `SpriteRenderer` 为例，`prefabRenderer` 和 `parent` 由 Inspector 提供：

```csharp
using PMR;
using UnityEngine;

var pool = new PMR_ComponentPool<SpriteRenderer>(
    prefabRenderer, parent, prewarmCount: 8, maxSize: 32);
var renderer = pool.Get();
renderer.color = Color.white;
pool.Return(renderer);
```

## 常用操作

| 操作 | 作用 |
| --- | --- |
| `Get()` | 取得组件；池空时创建预制体实例 |
| `Get(position, rotation, newParent)` | 取得组件并设置所属对象的变换 |
| `Return(component)` | 停用所属 GameObject 并归还 |
| `Prewarm(count)` / `Clear()` | 预创建 / 销毁空闲实例 |

`T` 必须继承 `Component`。池管理的是组件所在的整个 GameObject，`Clear` 和超容量归还都会销毁整个对象。

自行重置组件状态，不要重复归还；借出的实例需由持有方追踪。新实例的激活状态按预制体配置，必要时明确激活。
