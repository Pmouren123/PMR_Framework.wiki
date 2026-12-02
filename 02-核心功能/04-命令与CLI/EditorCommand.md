# EditorCommand：编辑器命令

[首页](../../Home) · [命令与 CLI](README) · [CLI 控制台](../../03-调试工具/02-命令调试/CLIConsole)

EditorCommand 用于编辑态的查询和操作，无需 System 宿主、Play Mode 或 `/gm -1`。它与运行时命令共用 CLI 控制台和查询窗口，但只编译到编辑器程序集。

## 定义命令

脚本放在 Editor 专用程序集，引用 `PMRFrameworkEditor` 和 `PMRFramework`。继承 `PMR.Editor.EditorCommand`，添加完整名称的 `[EditorCommandAttribute("命令名", "参数提示", "说明")]`，实现 `Execute(CliContext context)`；输入文本从 `context.Arguments` 读取。

- 查询覆盖 `IsReadOnly => true`。
- 可撤销修改在执行成功后调用 `RegisterUndo(() => ...)`，回调返回是否恢复成功。
- 使用 CLI 或 System Panel 的共享编辑器历史撤销；Unity 资源编辑仍需正确记录 Unity Undo、标脏和保存。

## 先试用内置命令

打开 `PMR_Framework > Debug > PMR CLI`：

| 输入 | 用途 |
| --- | --- |
| `/editor.echo test` | 测试编辑器输出 |
| `SelectionInfo` | 查询选中对象 |
| `AssetPing "Assets/My Folder/Config.asset"` | 定位资源 |
| `ToolBarUse Window/General/Console` | 触发 Unity 菜单 |

`ToolBarUse` 只报告菜单是否触发，不等待菜单启动的异步任务，也不登记 CLI 撤销。命令查询窗口可从模板创建 EditorCommand，生成后需实现业务逻辑。

单路径参数的快捷名称设置见 [EditorCommand 路径映射](EditorCommand路径映射)。源码位于框架 `Editor/CLIEditorCore/EditorCommand.cs`、`Commands/` 与 `CLIEditorCore.cs`。
