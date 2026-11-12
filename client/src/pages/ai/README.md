# 待接回的 AI 问答页

为后续恢复问答保留的页面，当前未注册到 `pages.json`。

## 文件树

```text
ai/
├── index.vue  # 问答输入、会话历史和题目预填入口
└── README.md  # 本层目录说明
```

## 维护入口

恢复时从 `index.vue` 和 [AI 请求封装](../../features/ai/README.md)入手。先把旧自动登录和设备级聊天缓存接入显式登录与账号隔离，再协调服务端路由和模型。原导航图标见[品牌资源](../../../../design/brand/README.md)。
