# PMR_Mailbox：顺序信箱

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

暂存待处理消息，之后按投递顺序取出。适合在更新阶段统一处理请求，避免收到请求时立即执行全部工作。

## 基本使用

```csharp
using PMR;

var mailbox = new PMR_Mailbox<int>(capacity: 32);
mailbox.Post(10);
if (mailbox.TryReceive(out int value))
    UnityEngine.Debug.Log(value);
```

## 常用操作

| 操作 | 作用 |
| --- | --- |
| `Post(item)` | 投递；满容量时丢弃最旧的一条 |
| `TryPost(item)` | 投递；满容量返回 `false`，原消息保留 |
| `TryReceive(out item)` | 取出并移除最早的消息 |
| `TryPeek(out item)` | 查看最早消息，不移除 |
| `Drain(list)` / `Clear()` | 将消息取到列表 / 丢弃全部待处理消息 |

不指定容量或容量不大于 0 时不限条数。信箱只保存消息，消费时机由持有它的 System 等使用方决定；跨线程收发使用 [PMR_ConcurrentMailbox](PMR_ConcurrentMailbox)。
