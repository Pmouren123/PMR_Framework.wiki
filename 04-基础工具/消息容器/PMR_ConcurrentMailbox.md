# PMR_ConcurrentMailbox：并发信箱

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

在线程之间投递和取出消息。适合后台任务生产纯数据，主线程稍后消费并更新 Unity 对象。

## 基本使用

```csharp
using PMR;

var mailbox = new PMR_ConcurrentMailbox<string>();
mailbox.Post("ready"); // 可在生产消息的线程调用。

// 在主线程的更新入口消费。
while (mailbox.TryReceive(out string message))
    UnityEngine.Debug.Log(message);
```

## 常用操作

| 操作 | 作用 |
| --- | --- |
| `Post(item)` / `TryPost(item)` | 投递消息；没有容量上限 |
| `TryReceive(out item)` | 取出并移除消息 |
| `TryPeek(out item)` | 查看队首消息 |
| `Drain(list)` / `Clear()` | 批量取出 / 清空 |

线程安全只覆盖信箱操作，消息载荷和 Unity API 不会因此变得线程安全。使用方仍需安排消费频率，避免后台持续生产导致积压。
