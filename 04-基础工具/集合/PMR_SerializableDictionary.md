# PMR_SerializableDictionary：可序列化字典

[首页](../../Home) · [基础工具目录](../README) · [本组目录](README)

## 用于什么

在需要 Unity 序列化的字段中保存键值映射，运行时按字典方式访问。适合随组件或配置资源保存的映射数据。

## 基本使用

在组件或资源类中声明字段：

```csharp
using PMR;
using UnityEngine;

[SerializeField]
private PMR_SerializableDictionary<string, int> values =
    new PMR_SerializableDictionary<string, int>();
```

## 常用操作

| 操作 | 作用 |
| --- | --- |
| `dictionary[key]` | 读取或覆盖指定键的值 |
| `Add(key, value)` | 添加新键；重复键会失败 |
| `TryGetValue(key, out value)` | 安全查询 |
| `Remove(key)` / `Clear()` | 删除 / 清空 |
| `ToDictionary()` | 取得独立的普通字典副本 |

可使用 `Keys`、`Values`、`Count` 和遍历。键和值本身也需要符合目标序列化方式支持的类型；工具不会把运行时数据自动写成磁盘存档。
