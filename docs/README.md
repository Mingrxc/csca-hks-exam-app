# 项目文档

维护架构、题库契约、联调步骤和发布记录。要找具体代码和运行命令，从仓库根说明开始。

## 文件树

```text
docs/
├── frontend-architecture.md          # 前端入口、分层、会话与页面状态
├── backend-architecture.md           # 后端分层、事务、数据约束与 API 契约
├── technology-stack.md               # 技术栈、依赖及平台概览
├── interface-language.md             # 界面语言、CSCA 题目语言与切换边界
├── question-bank-import-contract.md  # 题库源格式、媒体及导入行为
├── network-environments.md           # 开发者工具、真机联调与 API 域名配置
├── server-configuration.md           # 服务端配置及各次部署记录
├── deployment-status.md              # 历史部署与维护过程记录
├── release-1.5.1.md                  # v1.5.1 发布记录
├── release-1.5.2.md                  # v1.5.2 发布记录
├── release-1.5.3.md                  # v1.5.3 发布记录
├── release-1.5.4.md                  # v1.5.4 发布记录
├── release-1.5.5.md                  # v1.5.5 发布记录
├── release-1.6.0.md                  # v1.6.0 发布与部署记录
├── release-1.6.3.md                  # v1.6.3 版本、公告草稿和发布顺序
├── release-1.6.4.md                  # 英文题库、公告提醒修复与发布顺序
├── prompt/                           # 立项时的需求与实现提示
└── README.md                         # 本层目录说明
```

## 维护入口

- 查代码分层读[前端架构](frontend-architecture.md)和[后端架构](backend-architecture.md)。查题库导入或真机网络，从[题库契约](question-bank-import-contract.md)和[网络环境](network-environments.md)进入。
- 发布 v1.6.4 时看[发布说明](release-1.6.4.md)。服务器配置和历史操作看[配置记录](server-configuration.md)，立项资料看 [prompt](prompt/README.md)。
- 配置、启动和测试命令集中在[根 README](../README.md)。
