# PMR_ShareBox：共享盒

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

按类型和字符串 id 保存、查询或取走数据。适合需要精确查找某个条目的临时共享数据，不按队列顺序消费。

## 基本使用

```csharp
using PMR;

var box = new PMR_ShareBox();
box.Put<string>("phase", "running");
string current = box.Get<string>("phase");
bool removed = box.TryTake("phase", out string consumed);
```

## 常用操作

| 操作 | 作用 |
| --- | --- |
| `Put<T>(id, item)` | 保存；同类型同 id 时覆盖 |
| `TryGet<T>(id, out item)` | 查询并保留条目 |
| `TryTake<T>(id, out item)` | 查询并移除条目 |
| `Has<T>(id)` / `Count<T>()` | 判断条目存在 / 查看该类型数量 |
| `Clear()` | 丢弃全部条目 |

引用类型可使用 `Get<T>(id)`、`Take<T>(id)`，无值返回空。查询使用写入时的相同类型，id 不能为空。

共享盒由使用方持有，不会自动注册到框架，也不会自动处理条目的资源释放。
