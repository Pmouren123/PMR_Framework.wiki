# Event：变化通知

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用来做什么

Event 在功能之间传递“发生了变化”的通知。例如数据修改后，通知其他对象刷新显示。当前权威状态保存在 Model，接收方可以随时重新读取。

| 类型 | 用途 |
| --- | --- |
| `PMR_Event` | 无参通知 |
| `PMR_Event<T>` | 携带一个数据载荷的通知 |

## 定义与发送

把同一功能的事件集中在一个事件中心中：

```csharp
using PMR;

public static class CounterEvents
{
    public static readonly PMR_Event<int> Changed = new PMR_Event<int>();
}
```

状态修改成功后，调用 `CounterEvents.Changed.Invoke(newValue)`。需要多个参数时，可以定义一个载荷结构，再使用 `PMR_Event<载荷类型>`。

## 订阅与取消

| 操作 | 用途 |
| --- | --- |
| `Register(handler)` | 持续订阅，诊断归属默认记为 Global |
| `Register(handler, 1)` | 只接收一次通知，诊断归属默认记为 Global |
| `Register(handler, scope, sceneName)` | 持续订阅，并显式登记诊断归属 |
| `Register(handler, count, scope, sceneName)` | 同时指定触发次数和诊断归属；次数最少为 1 |
| `UnRegister(handler)` | 取消自己的订阅 |
| `Clear()` | 清空该事件的全部订阅，由事件持有者决定何时使用 |

System 通常在 `OnInitSystem` 订阅，在 `OnDisposeSystem` 取消。普通组件可在 `OnEnable` / `OnDisable` 成对处理。匿名回调需保存同一个委托，以便取消。

## 订阅归属标记的作用

Event 没有 `EventAlias` / `EventTag` 这样的注册特性。事件统计按事件声明类型和字段名组织事件，例如 `CounterEvents.Changed`；订阅时填写的 `scope`、`sceneName` 用来说明某个监听者的登记归属。

以下代码假定接收方已有 `void OnCounterChanged(int value)` 方法：

```csharp
// 初始化时：在事件统计中将这条订阅标明为 Scene / Battle。
CounterEvents.Changed.Register(
    OnCounterChanged,
    PMR_RegistrationScope.Scene,
    "Battle");

// 接收方释放时：主动取消同一个委托。
CounterEvents.Changed.UnRegister(OnCounterChanged);
```

| 参数或行为 | 含义与边界 |
| --- | --- |
| `scope` | `PMR_RegistrationScope.Global` 或 `Scene`；注意与注册特性使用的 `FrameworkType.Main / Scene` 枚举不同 |
| `sceneName` | Scene 标记的说明字符串，建议与实际场景入口的 `FrameworkKey` 保持一致；不会据此查找入口或验证归属；Global 不保留该字符串 |
| 省略归属参数 | 固定记为 Global，不根据监听方法所属 System、组件或当前场景自动推断 |
| `Invoke(value)` | 向该事件实例的全部监听者派发，忽略这些诊断标记；不同场景标记不会形成隔离通道 |
| 场景退出 | 不会仅因标记为 Scene 而自动退订；仍需在接收方生命周期中取消 |

同一个委托重复 `Register` 会被忽略，不会刷新次数或归属。需要修改这条订阅的配置时，先 `UnRegister`，再按新参数注册。达到次数上限的订阅会自动移除；普通 C# 对象的持续订阅应主动清理。

与 System、Model 标签的对照见 [注册特性与面板标签](注册特性与面板标签)。

## 使用注意

- Event 立即通知，不保存历史，也不自动排队；需要稍后消费时使用消息容器。
- Scene 归属标记只用于说明订阅身份，不会自动隔离事件或替你取消订阅。
- 取消订阅应跟随接收方生命周期。一个监听器报错不会阻止其他监听器，但业务修改不会因此自动回滚。

需要查看订阅对象和触发次数时，使用编辑器的“事件统计”工具。
