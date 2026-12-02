# PMR_LRUCache：最近使用缓存

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

缓存数量有限、可以重新计算的数据。容量满时自动移除最久未使用的条目，适合查询结果等临时数据。

## 基本使用

```csharp
using PMR;

var cache = new PMR_LRUCache<string, int>(capacity: 32);
cache.Put("result", 10);
bool found = cache.TryGet("result", out int value);
```

## 常用操作

| 操作 | 作用 |
| --- | --- |
| `Put(key, value)` | 写入或覆盖，更新使用顺序 |
| `TryGet(key, out value)` | 查询，命中时更新使用顺序 |
| `ContainsKey(key)` | 判断存在，不更新使用顺序 |
| `PutAndGetEvicted(key, value)` | 写入并返回被淘汰的键；未淘汰返回默认值 |
| `Remove(key)` / `Clear()` | 删除单项 / 清空 |

`Count` 和 `Capacity` 用于查看大小；传入非正容量时使用默认容量 16。淘汰只移除条目，不自动释放值持有的外部资源。
