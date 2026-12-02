# PMR_ColorDebug：分类彩色日志

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

通过统一的前缀和颜色区分普通信息、成功、警告与错误，方便在 Unity Console 中观察运行流程。

## 基本使用

```csharp
using PMR;

PMR_ColorDebug.Info("开始处理请求");
PMR_ColorDebug.Success("处理完成");
PMR_ColorDebug.Warning("目标尚未就绪");
```

## 常用操作

| 方法 | 作用 |
| --- | --- |
| `Log(message)` | 普通日志 |
| `Log(message, color)` | 自定义颜色 |
| `Info` / `Success` | 信息 / 成功提示 |
| `Warning` / `Error` / `Fatal` | 警告 / 错误 / 严重错误提示 |
| `Highlight` | 突出显示重要信息 |

可传入 Unity 对象作为 `context`，方便从日志定位对象。此工具用于调试输出，调用受编辑器或调试构建条件控制，不应依赖日志执行必要业务逻辑。
