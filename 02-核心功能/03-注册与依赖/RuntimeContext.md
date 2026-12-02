# RuntimeContext：运行上下文

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用于什么

`PMR_RuntimeContext` 提供当前执行阶段的作用域、场景归属和服务容器。适合扩展框架或编写需要识别当前归属的通用代码。

普通业务通常直接使用明确的全局或场景入口，不必手动设置上下文。

## 常用功能

| API | 用途 |
| --- | --- |
| `CurrentScope` | 读取当前 Global / Scene 作用域 |
| `CurrentSceneName` | 读取当前场景归属标识 |
| `CurrentServices` | 读取当前服务容器 |
| `Push(scope, key, services)` | 临时切换上下文，结束时恢复 |

```csharp
using (PMR_RuntimeContext.Push(
    PMR_RegistrationScope.Scene, owner.FrameworkKey, owner.Services))
{
    // 在明确的场景上下文中执行同步操作。
}
```

上下文针对当前线程，不能把它当作跨 `await` 的异步上下文使用。
