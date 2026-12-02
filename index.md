# PMR Framework：AI 阅读入口

[Wiki 首页](Home) · [完整文档索引](文档索引)

供 AI 检索 PMR Framework 文档使用。先根据任务选择页面，再读取相关 API、示例和限制；无需一次加载全部文档。

- **框架**：PMR（Per Module Revolution），面向 Unity 的分层双态开发框架。
- **适用版本**：2.0.0；具体 API 以所使用版本的源码为准。
- **链接约定**：所有文档链接均相对于本页，不带 `.md` 后缀。在线按相对路径访问；本地读取时在路径末尾添加 `.md`。

## 框架概览

- System 负责业务入口与流程，Model 保存运行状态，Command 封装操作，Event 通知变化。
- MainFrameWork 管理 Global 对象，ScenesFramework 管理所属场景对象。
- 编辑态配置资源和引用，运行态由框架装配、初始化和释放业务实例。
- CLI、CLIRuntimeHelper 与核心运行时属于 PMRFramework。
- 调试面板和编辑器扩展属于 PMRFrameworkEditor；可选模块拥有自己的接入文档和程序集。

## 推荐阅读顺序

1. [Wiki 首页](Home)
2. [框架概览](01-快速开始/框架概览)
3. [接入指南](01-快速开始/接入指南)
4. [System业务调用](02-核心功能/02-业务与状态/System业务调用)
5. [Command](02-核心功能/04-命令与CLI/Command)
6. [完整文档索引](文档索引)

## 按任务定位

- [接入与启动](01-快速开始/接入指南)
- [启动失败](01-快速开始/接入与运行排查)
- [生命周期与异步就绪](02-核心功能/01-入口与生命周期/初始化顺序与就绪)
- [场景归属](02-核心功能/01-入口与生命周期/ScenesFramework)
- [直接调用与查询](02-核心功能/02-业务与状态/System业务调用)
- [命令与撤销](02-核心功能/04-命令与CLI/Command)
- [游戏内 CLI](02-核心功能/04-命令与CLI/CLI运行时接入)
- [编辑器命令](02-核心功能/04-命令与CLI/EditorCommand)
- [运行数据调试](03-调试工具/README)
- [模块安装与维护](05-包管理与扩展/包管理器使用指南)
- [AI 包管理](05-包管理与扩展/AI包管理接口)
- [游戏业务结构](06-工程与排查/项目结构与代码规范)
- [程序集与构建](06-工程与排查/程序集与构建检查)
- [架构图与机制](07-框架架构图/README)

## 阅读与实现时的关键约定

- 文档与实现不一致时，以当前版本运行时源码为依据；可选模块 API 以实际安装版本为准。
- Get/TryGet 只查询，不创建、初始化或跨 Global/Scene 归属回退。
- 带注册特性的 System/Model 由匹配入口自动创建，不要重复 Create。
- 业务调用等待框架同步就绪；IsReady/Ready 不代表异步资源已加载完成。
- System 初始化和释放使用 PMR 钩子，帧更新使用 PMR 更新接口。
- Command 通过宿主执行；成功修改后用 RegisterUndo 保存本次目标与恢复操作。
- 撤销从原调用通道发起；编辑器 CLI 与 System Panel 共享历史，运行时与 System 通道各自独立。
- 核心依赖 Addressables、uGUI 和 TextMeshPro；CLIRuntimeHelper 无需 PMR UI 模块。
- 安装模块不等于已完成编译、资源接线或业务验证。
- 仅通过文档和源码检查，不能宣称已通过 Unity 运行或目标 Player 验证。
- 在实际框架仓库中开展 AI 开发时，先读该仓库 AGENTS.md，再由 Skills/skill-bus/SKILL.md 路由到相关技能。

## 全部文档

### 01-快速开始

- [🚀 快速开始](01-快速开始/README)
- [接入与运行排查](01-快速开始/接入与运行排查)
- [接入指南](01-快速开始/接入指南)
- [🧭 框架概览](01-快速开始/框架概览)

### 02-核心功能

- [MainFrameWork：全局入口](02-核心功能/01-入口与生命周期/MainFrameWork)
- [入口与生命周期](02-核心功能/01-入口与生命周期/README)
- [SceneGameObjectRouter：场景对象路由](02-核心功能/01-入口与生命周期/SceneGameObjectRouter)
- [ScenesFramework：场景入口](02-核心功能/01-入口与生命周期/ScenesFramework)
- [初始化顺序与就绪](02-核心功能/01-入口与生命周期/初始化顺序与就绪)
- [框架事件与场景回调](02-核心功能/01-入口与生命周期/框架事件与场景回调)
- [调度器与生命周期](02-核心功能/01-入口与生命周期/调度器与生命周期)
- [Event：变化通知](02-核心功能/02-业务与状态/Event)
- [Model：运行状态](02-核心功能/02-业务与状态/Model)
- [业务与状态](02-核心功能/02-业务与状态/README)
- [System：业务系统](02-核心功能/02-业务与状态/System)
- [System 业务调用](02-核心功能/02-业务与状态/System业务调用)
- [注册特性与面板标签](02-核心功能/02-业务与状态/注册特性与面板标签)
- [注册与依赖](02-核心功能/03-注册与依赖/README)
- [RuntimeContext：运行上下文](02-核心功能/03-注册与依赖/RuntimeContext)
- [RuntimeRegistry：启动注册](02-核心功能/03-注册与依赖/RuntimeRegistry)
- [ServiceContainer：服务与依赖](02-核心功能/03-注册与依赖/ServiceContainer)
- [服务装配与流程元数据](02-核心功能/03-注册与依赖/服务装配与流程元数据)
- [CLI：文本调用业务命令](02-核心功能/04-命令与CLI/CLI)
- [CLI Runtime：接入游戏内输入与输出](02-核心功能/04-命令与CLI/CLI运行时接入)
- [Command：执行与撤销操作](02-核心功能/04-命令与CLI/Command)
- [EditorCommand：编辑器命令](02-核心功能/04-命令与CLI/EditorCommand)
- [EditorCommand 路径映射](02-核心功能/04-命令与CLI/EditorCommand路径映射)
- [命令与 CLI](02-核心功能/04-命令与CLI/README)
- [会话、输出与自定义参数](02-核心功能/04-命令与CLI/会话输出与自定义参数)
- [异步命令与执行结果](02-核心功能/04-命令与CLI/异步命令与执行结果)
- [PMR_SO：资源基类](02-核心功能/05-资源与配置/PMR_SO)
- [资源与配置](02-核心功能/05-资源与配置/README)
- [核心功能](02-核心功能/README)

### 03-调试工具

- [事件统计](03-调试工具/01-运行实例/EventStats)
- [Model Panel](03-调试工具/01-运行实例/ModelPanel)
- [运行实例调试](03-调试工具/01-运行实例/README)
- [System Panel](03-调试工具/01-运行实例/SystemPanel)
- [CLI 命令查询](03-调试工具/02-命令调试/CLICommandQuery)
- [CLI 控制台](03-调试工具/02-命令调试/CLIConsole)
- [命令调试](03-调试工具/02-命令调试/README)
- [调试工具](03-调试工具/README)

### 04-基础工具

- [基础工具](04-基础工具/README)
- [PMR_MonoSingleton：组件单例](04-基础工具/单例/PMR_MonoSingleton)
- [PMR_Singleton：普通对象单例](04-基础工具/单例/PMR_Singleton)
- [单例](04-基础工具/单例/README)
- [PMR_ComponentPool：组件对象池](04-基础工具/对象池/PMR_ComponentPool)
- [PMR_GameObjectPool：GameObject 对象池](04-基础工具/对象池/PMR_GameObjectPool)
- [PMR_ObjectPool：普通对象池](04-基础工具/对象池/PMR_ObjectPool)
- [对象池](04-基础工具/对象池/README)
- [PMR_Interpolator：位置旋转插值器](04-基础工具/数学/PMR_Interpolator)
- [数学](04-基础工具/数学/README)
- [PMR_ConcurrentMailbox：并发信箱](04-基础工具/消息容器/PMR_ConcurrentMailbox)
- [PMR_Mailbox：顺序信箱](04-基础工具/消息容器/PMR_Mailbox)
- [PMR_PooledMailbox：多类型信箱](04-基础工具/消息容器/PMR_PooledMailbox)
- [PMR_ShareBox：共享盒](04-基础工具/消息容器/PMR_ShareBox)
- [PMR_SingleSlotMailbox：单槽信箱](04-基础工具/消息容器/PMR_SingleSlotMailbox)
- [消息容器](04-基础工具/消息容器/README)
- [PMR_AopLogger：调用与耗时日志](04-基础工具/诊断/PMR_AopLogger)
- [PMR_ColorDebug：分类彩色日志](04-基础工具/诊断/PMR_ColorDebug)
- [诊断](04-基础工具/诊断/README)
- [PMR_LRUCache：最近使用缓存](04-基础工具/集合/PMR_LRUCache)
- [PMR_SerializableDictionary：可序列化字典](04-基础工具/集合/PMR_SerializableDictionary)
- [PMR_SerializableTuple：可序列化元组](04-基础工具/集合/PMR_SerializableTuple)
- [集合](04-基础工具/集合/README)

### 05-包管理与扩展

- [AI 包管理接口](05-包管理与扩展/AI包管理接口)
- [📦 包管理与扩展](05-包管理与扩展/README)
- [📥 包管理器使用指南](05-包管理与扩展/包管理器使用指南)
- [🔧 模块安装与维护](05-包管理与扩展/模块安装与维护)
- [🧩 模块开发与分发](05-包管理与扩展/模块开发与分发)

### 06-工程与排查

- [工程与排查](06-工程与排查/README)
- [常见问题与排查](06-工程与排查/常见问题与排查)
- [批量创建脚本](06-工程与排查/批量创建脚本)
- [源码目录](06-工程与排查/源码目录)
- [程序集与构建检查](06-工程与排查/程序集与构建检查)
- [项目结构与代码规范](06-工程与排查/项目结构与代码规范)

### 07-框架架构图

- [框架运行全景](07-框架架构图/01-框架运行全景)
- [场景归属与查询](07-框架架构图/02-场景归属与查询)
- [生命周期与调度](07-框架架构图/03-生命周期与调度)
- [命令执行与撤销](07-框架架构图/04-命令执行与撤销)
- [框架架构图](07-框架架构图/README)

### 入口页

- [PMR Framework 使用手册](Home)
- [PMR 框架 Wiki](PMR框架wiki)
- [文档索引](文档索引)
