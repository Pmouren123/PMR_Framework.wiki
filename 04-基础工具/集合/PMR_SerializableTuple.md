# PMR_SerializableTuple：可序列化元组

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

将两到四个值组合成一个可序列化的数据项，适合简单成对数据或小型组合值。

## 基本使用

```csharp
using PMR;

var entry = PMR_SerializableTuple.Create("speed", 10f);
string name = entry.Item1;
float value = entry.Item2;
entry.Item2 = 12f;
```

## 常用方式

| 形式 | 作用 |
| --- | --- |
| `PMR_SerializableTuple<T1, T2>` | 两个值 |
| `PMR_SerializableTuple<T1, T2, T3>` | 三个值 |
| `PMR_SerializableTuple<T1, T2, T3, T4>` | 四个值 |
| `Create(...)` | 根据参数类型创建组合 |
| `Item1` 至 `Item4` | 读取和修改各项 |

也支持解构和对应普通元组的转换。各项类型仍需被目标序列化方式支持；数据含义复杂或字段较多时，使用有明确字段名的数据类更易维护。
