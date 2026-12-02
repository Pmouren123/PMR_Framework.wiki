# PMR_Interpolator：位置旋转插值器

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

让对象位置和旋转平滑追向目标，适合表现跟随和位置修正。可选择线性平滑或弹性效果。

## 基本使用

```csharp
using PMR;
using UnityEngine;

var smoother = new PMR_Interpolator();
smoother.SetTransform(transform.position, transform.rotation);
smoother.Snap();
smoother.SetTransform(targetPosition, targetRotation);

// 在每帧更新入口调用。
smoother.Apply(transform, Time.deltaTime);
```

## 常用操作

| 操作 | 作用 |
| --- | --- |
| `SetPosition` / `SetRotation` / `SetTransform` | 设置新的目标 |
| `Update(deltaTime)` | 推进插值并取得位置、旋转结果 |
| `Apply(transform, deltaTime)` | 推进并直接写入 Transform |
| `Snap()` | 立即采用当前目标 |
| `Reset()` | 清除跟随状态，准备重新使用 |

`Mode` 选择模式，`LinearSpeed` 调整跟随速度；序列化字段还可配置弹性参数。工具不会自动每帧运行，需由使用方持续推进；仅设置位置时，也要注意初始化旋转，避免覆盖成默认旋转。
