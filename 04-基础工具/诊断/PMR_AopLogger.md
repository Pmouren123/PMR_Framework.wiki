# PMR_AopLogger：调用与耗时日志

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

记录方法进入、返回、异常和耗时，适合定位某一步是否执行及大致花费时间。

## 基本使用

在需要观察的方法内成对调用：

```csharp
using PMR;

PMR_AopLogger.TraceEntry();
PMR_AopLogger.TraceProfileStart();
// 执行需要观察的工作。
PMR_AopLogger.TraceProfileEnd();
PMR_AopLogger.TraceExit();
```

## 常用操作

| 方法 | 作用 |
| --- | --- |
| `TraceEntry(args)` | 记录进入，可附参数 |
| `TraceExit(returnValue)` | 记录返回，可附返回值 |
| `TraceException(exception)` | 记录异常信息 |
| `TraceProfileStart()` / `TraceProfileEnd()` | 开始计时 / 输出耗时 |

通常自动使用调用位置作为日志名称。计时起止放在同一方法中配对，适合简单顺序测量。日志特性本身不会自动为每个方法插入调用；需要显式调用或已有的接入逻辑。
