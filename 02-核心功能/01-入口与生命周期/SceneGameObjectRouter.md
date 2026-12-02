# SceneGameObjectRouter：场景对象路由

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用于什么

给场景对象配置查询名称，让业务通过路径或别名取得同场景 GameObject。适合需要集中维护对象引用的场景。

## 如何配置

1. 确认场景中有一个 `ScenesFramework`。
2. 添加 `SceneGameObjectRouter` 组件。
3. 在 Inspector 的 Routes 中填写路径或别名，拖入同场景目标。
4. 通过目标场景入口查询。

```csharp
// owner 是明确选定的 ScenesFramework。
bool found = owner.TryGetGameObject("Actors/Focus", out var target);
```

## 常用操作

以下方法都通过场景入口调用：

| 方法 | 用途 |
| --- | --- |
| `Router(path)` / `GetGameObject(path)` | 取得目标，找不到返回空 |
| `TryGetGameObject(path, out target)` | 查询并判断是否成功 |
| `HasRouter` / `HasGameObject(path)` | 检查 Router 或目标是否可用 |
| `RegisterGameObject(path, target)` | 新增映射 |
| `UpdateGameObject(path, target)` | 更新已有映射 |
| `UnregisterGameObject(path)` / `ClearGameObjects()` | 移除映射 |

## 注意事项

每个场景入口接受一个 Router。路径区分大小写；重复路径视为歧义，目标销毁或移动到其他场景后查询为空。

增删路由只改变映射，不会创建、移动或销毁目标 GameObject。
