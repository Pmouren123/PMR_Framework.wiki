# PMR_PooledMailbox：多类型信箱

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

在一个对象中接收多种类型的消息，每种类型分别按顺序消费。适合一个 System 接收多类请求。

## 基本使用

```csharp
using PMR;

var mailbox = new PMR_PooledMailbox();
mailbox.Put<int>(10);
mailbox.Put<string>("ready");
bool found = mailbox.TryTake(out int amount);
```

## 常用操作

| 操作 | 作用 |
| --- | --- |
| `Put<T>(item)` | 投递到该类型的队列 |
| `TryGet<T>(out item)` | 查看该类型最早消息，不移除 |
| `TryTake<T>(out item)` | 取出并移除该类型最早消息 |
| `Count<T>()` / `TypeCount` | 查看类型内消息数 / 有消息的类型数 |
| `Clear()` | 丢弃全部消息 |

引用类型还可使用 `Get<T>()`、`Take<T>()`，无值返回空。类型分别存放，不能用基类类型自动取得派生类型队列中的消息。

池化只复用内部容器，不会替使用方释放消息自身持有的资源；跨线程收发请选择 [PMR_ConcurrentMailbox](PMR_ConcurrentMailbox)。
