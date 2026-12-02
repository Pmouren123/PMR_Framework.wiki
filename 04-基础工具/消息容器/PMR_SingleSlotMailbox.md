# PMR_SingleSlotMailbox：单槽信箱

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

只保留一个待处理值，适合关注最新目标、最新请求的功能，不必积累每一次中间变化。

## 基本使用

```csharp
using PMR;

var mailbox = new PMR_SingleSlotMailbox<int>();
mailbox.Post(1);
mailbox.Post(2); // 最新值替换旧值。
mailbox.TryReceive(out int latest); // 取出 2 并清空。
```

## 常用操作

| 操作 | 作用 |
| --- | --- |
| `Post(item)` | 写入，覆盖已占用槽位 |
| `TryPost(item)` | 仅空槽位可写入；已占用返回 `false` |
| `TryReceive(out item)` | 取出并清空 |
| `TryPeek(out item)` | 查看，不清空 |
| `HasItem` / `Clear()` | 判断有无待处理值 / 清空 |

每条请求都必须处理时应使用 [PMR_Mailbox](PMR_Mailbox)。此工具不提供跨线程安全保证。
