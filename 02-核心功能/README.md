# 核心功能

[首页](../Home)

按职责选择分组，再进入具体功能页。

| 分组 | 适用问题 | 功能 |
| --- | --- | --- |
| [01-入口与生命周期](01-入口与生命周期/README) | 运行环境由谁建立，谁调度生命周期，对象何时释放 | MainFrameWork、ScenesFramework、RuntimeScheduler、SceneGameObjectRouter |
| [02-业务与状态](02-业务与状态/README) | 如何调用业务、组织流程、存储状态与通知变化 | System、Call / Query、Model、Event |
| [03-注册与依赖](03-注册与依赖/README) | 如何声明托管对象并连接服务 | RuntimeRegistry、ServiceContainer、RuntimeContext |
| [04-命令与 CLI](04-命令与CLI/README) | 如何封装、调用和撤销操作，如何接入游戏内控制台与编辑器命令 | Command、CLI、EditorCommand、路径映射与独立会话 |
| [05-资源与配置](05-资源与配置/README) | 如何制作由 Inspector 配置的资源 | PMR_SO |

首次接入先看[接入指南](../01-快速开始/接入指南)；需要理解框架完整运行逻辑时，查看[框架运行全景](../07-框架架构图/01-框架运行全景)。

安装可选功能包见[包管理与扩展](../05-包管理与扩展/README)；查询为空、依赖缺失、CLI 命令不出现等问题见[常见问题与排查](../06-工程与排查/常见问题与排查)。
