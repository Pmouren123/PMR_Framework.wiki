# CLI 命令查询

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用于什么

查找公开的 CLICommand 和 EditorCommand，了解用法、参数提示和宿主，再把命令填入控制台。也可收藏常用命令、建立自己的快捷目录，或从模板创建命令脚本。

## 打开方式

选择 `PMR_Framework > Debug > PMR CLI 命令查询`。非 Play 状态可查看 EditorCommand；进入 Play Mode 后还显示宿主已注册、初始化并处于当前范围内的 CLICommand。

## 查询与使用

1. 在左侧搜索命令，或展开分类文件夹。
2. 选中命令，查看右侧用法、参数提示、说明、别名及宿主；EditorCommand 显示其编辑器通道归属。
3. 需要检查定义时，使用脚本定位入口。
4. 点击“填入 CLI”或双击命令，将它准备到独立控制台，再补齐参数执行。
5. 支持路径映射的 EditorCommand 会显示映射 SO 编辑区域，配置方法见[路径映射指南](../../02-核心功能/04-命令与CLI/EditorCommand路径映射)。

填入与双击只准备输入，不会自动执行。查询窗口和控制台可分别停靠、缩放，关闭任一窗口不释放共享会话。

## 注册分类与自定义目录

| 设置 | 用途 |
| --- | --- |
| `[CommandAlias("调整计数")]` | 查询中的显示名称 |
| `[CommandTag("示例", "计数")]` | 按注册元数据组织的分类文件夹 |
| `RegisterCLICommand` 的 `Tag` | `/help` 帮助分类，与查询文件夹独立 |
| `RegisterCLICommand` 的 `Aliases` | 可输入的替代调用名 |
| 右键“设为常用” | 把当前命令加入“常用”；再次右键可取消 |
| “新建文件夹”与“加入文件夹” | 建立自己的多级快捷目录 |

EditorCommand 固定归入 `EditorCommand` 根分类，`CommandTag` 可继续细分子目录。未设置 Tag 的命令使用窗口提供的默认分组。

点击顶部“新建”或使用树节点右键菜单，选择“新建文件夹”；在自定义目录中可创建子文件夹或顶层文件夹。文件夹名不能空白、包含斜杠/换行或与同级名称重复。右键命令，选择“加入文件夹/<目录路径>”；在快捷入口上可“从此文件夹移除”。

常用列表和自定义目录保存在当前项目的本机 `EditorPrefs` 中，不修改命令的注册特性，不创建 Project 文件夹，也不会随脚本自动分享给其他开发者。删除自定义文件夹会移除其子目录与快捷入口，命令脚本、注册分组和常用列表保留。同一个命令可以加入多个目录；快捷入口仍只在对应命令当前可用时显示。

## 从模板新建命令

点击“新建”，或右键选择“新建 CLICommand（模板）” / “新建 EditorCommand（模板）”：

1. 填写类名、命名空间、CLI 调用名、参数提示和说明，选择保存目录；调用名不带 `/`，也不能含空白。
2. CLICommand 还需填写已编译的公开、非抽象 `PMR_BaseSystem` 派生类型；重名时使用完整命名空间。EditorCommand 可选择启用路径映射。
3. 检查代码预览，点击“从模板创建”，然后实现生成脚本中的业务逻辑和必要的撤销回调。
4. 等待 Unity 编译。EditorCommand 自动发现；CLICommand 需要宿主就绪后显示。从自定义目录中创建时，快捷入口会在命令可用后出现在该目录。

| 类型 | 默认保存目录 | 程序集要求 |
| --- | --- | --- |
| CLICommand | `Assets/Scripts/Commands` | 运行时程序集，引用 `PMRFramework` 和宿主所在程序集 |
| EditorCommand | `Assets/Editor/Commands` | Editor 专用程序集，引用 `PMRFrameworkEditor` 和 `PMRFramework` |

CLICommand 模板生成 `CliCommand<HostSystem, string>` 与 `RegisterCLICommand`；EditorCommand 模板生成 `EditorCommand` 与 `EditorCommandAttribute`。两个模板都保留待实现入口，创建完成不代表操作逻辑已经可用。可在创建窗口选择自己的模板文件，预览确认所有占位符已替换。

保存位置必须在当前项目 `Assets` 内；CLICommand 不能位于 `Editor` 目录。EditorCommand 选择非 Editor 路径时会追加 `Editor/Commands`。创建器检查已有脚本/Meta、重复类型及已识别目标程序集的引用，避免覆盖现有文件；新默认目录的最终编译结果仍应在 Unity Console 确认。

## 可用性边界

查询不会创建 System 或 Command。运行时命令只在宿主已就绪时出现；实际执行还会检查权限、范围和参数。EditorCommand 无需运行时框架或 `/gm -1`，完整写法与 AI 调用见 [EditorCommand](../../02-核心功能/04-命令与CLI/EditorCommand)。

源码依据：`Editor/CLIEditorCore/PMR_CliCommandWindow.cs`、`CliCommandBrowserLayout.cs`、`CliCommandCreateWindow.cs`、`CliCommandFolderWindow.cs`、`CliCommandScriptTemplate.cs` 与 `Templates/`。
