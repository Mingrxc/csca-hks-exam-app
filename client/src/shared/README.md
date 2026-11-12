# 前端共享逻辑

供多个业务复用的基础能力，包括登录会话、请求状态和通用对话框。

## 文件树

```text
shared/
├── auth/         # 令牌、会话代次、登录提示和受保护导航
├── composables/  # 请求加载状态、失败与响应顺序控制
├── ui/           # 异步确认等共用界面操作
└── README.md     # 本层目录说明
```

## 维护入口

登录改动从 [auth](auth/README.md) 开始，页面请求状态从 [composables](composables/README.md) 开始，确认弹窗看 [ui](ui/README.md)。领域规则放到 [features](../features/README.md) 对应模块。
