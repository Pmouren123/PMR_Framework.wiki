# System Panel

[首页](../../Home) · [分类目录](../README) · [本组目录](README)

## 用于什么

查看运行中的 System，定位它所在的对象和脚本，并执行它托管的 Command。适合验证业务操作，不必为每个测试操作临时编写按钮。

## 打开方式

进入 Play Mode，选择 `PMR_Framework > Debug > System Panel`。

## 怎么用

1. 在左侧搜索或按 Global / Scene 分类选择一个 System。
2. 在右侧查看该 System 的挂载对象和 Command 列表。
3. 展开需要的 Command，填写参数，点击 `Execute`。
4. 需要撤销时，点击顶部“撤销上一条”。

左侧先按注册归属分为 Global / Scene，再按 `SystemTag` 的参数顺序生成多级目录，末级条目使用 `SystemAlias`；未配置别名时显示类型名。标签可以参与搜索，但不会创建实例或改变执行顺序。参数与继承规则见 [注册特性与面板标签](../../02-核心功能/02-业务与状态/注册特性与面板标签)。

| 控件 | 用途 |
| --- | --- |
| System 的 `Script` | 在 Project 中定位脚本 |
| System 的 `Object` | 在 Hierarchy 中定位挂载对象 |
| Command 的 `Script` | 定位该操作的脚本 |
| Command 的 `Execute` | 使用当前参数执行操作 |

## 注意事项

- Command 不需要公开 CLI 名称，也可以在此执行；使用 `[HideCommandInPanel]` 可隐藏内部操作。
- 参数输入支持常用标量、枚举、向量和 Unity 对象引用。不支持的类型会禁用执行，可改从业务代码调用。
- 面板中的参数属于当前 Command 实例，不会保存到场景或资源。
- 撤销与 [CLI 控制台](../02-命令调试/CLIConsole) 共用最近 5 条成功、非只读且有撤销凭据的执行记录，只能撤销最新入栈记录；各 System 的 ExecuteCommand 直接调用历史独立。
- 可逆操作在修改成功后调用 `RegisterUndo(...)` 登记本次凭据；不需要撤销特性、Undo 重写或 CLI 名称。失败、只读和未登记凭据的执行均不入栈，不占容量，也不改变已有撤销目标。示例见 [Command](../../02-核心功能/04-命令与CLI/Command)。
