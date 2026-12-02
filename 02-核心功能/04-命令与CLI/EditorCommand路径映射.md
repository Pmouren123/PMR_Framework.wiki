# EditorCommand 路径映射

[首页](../../Home) · [EditorCommand](EditorCommand) · [CLI 控制台](../../03-调试工具/02-命令调试/CLIConsole)

为接收单个路径参数的 EditorCommand 添加 `[EditorCommandPathMapping]`，即可保存「名称 → 路径」映射。各命令独立使用 `EditorCommandPathMappingConfig`，资源位于 `Assets/PMRProjectSettings/CLI/<命令名>PathMappings.asset`。

## 在编辑器中设置

1. 打开 `PMR_Framework > Debug > PMR CLI`。
2. 展开「EditorCommand 路径映射」，选择支持映射的命令；也可从命令查询详情进入。
3. 显式创建配置 SO，填写名称与目标路径并保存。
4. 输入名称调用，例如 `ToolBarUse Console`。ToolBarUse 的默认映射包含 Console、CLI 和 CLICommands。

修改支持 Unity Edit/Undo，保存后下一次调用生效，不进入 CLI 撤销历史。查询不会自动创建配置。

## 匹配规则

- 名称不区分大小写，可包含中文和空格。
- 按完整参数匹配一次，支持成对外层引号，不递归展开。
- 未命中或没有配置时保留原参数；重复名称、空目标路径会报错。
- 仅标记的编辑器命令参与解析，业务命令无需重复实现映射。

## AI 修改入口

`pmr_cli` 的 `mapping_get`、`mapping_set`、`mapping_remove` 操作同一份配置。传入命令名以及对应的 `mapping_alias` / `mapping_path`；读取后用返回的 `revision` 作为写入的 `expected_revision`。遇到 `MAPPING_CONFLICT` 时读取最新配置、合并后再写入。

源码位于框架 `Editor/CLIEditorCore/EditorCommandPathMappingConfig.cs`、`EditorCommandPathMappingStore.cs` 与 `PMR_CLIBridge.cs`。
