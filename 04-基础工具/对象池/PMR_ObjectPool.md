# PMR_ObjectPool：普通对象池

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

复用普通 C# 对象，减少临时集合、请求对象等反复创建带来的分配。适合需要明确借出、归还过程的对象。

## 基本使用

```csharp
using PMR;
using System.Collections.Generic;

var pool = new PMR_ObjectPool<List<int>>(
    () => new List<int>(),
    onReturn: list => list.Clear(),
    maxSize: 32);

var items = pool.Get();
items.Add(1);
pool.Return(items);
```

## 常用操作

| 操作 | 作用 |
| --- | --- |
| `Get()` / `Return(item)` | 借出和归还对象 |
| `Prewarm(count)` | 预先创建指定数量的空闲对象 |
| `Clear()` | 清理池内空闲对象 |
| `Count` | 查看当前空闲对象数量 |

构造时可设置 `onGet`、`onReturn`、`onDestroy`，分别处理使用前准备、归还清理和移出池时的资源释放。

`maxSize` 限制归还时保留的空闲数量，0 表示不限。预热数量需自行控制；不要重复归还同一对象，`Clear` 也不会收回正在使用的对象。
