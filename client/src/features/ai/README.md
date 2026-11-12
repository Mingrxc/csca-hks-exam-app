# AI 客户端接口

为待接回的 AI 问答页保留的请求封装。请求携带当前界面语言，服务端路由当前未挂载。

## 文件树

```text
ai/
├── api.ts     # 问答请求、消息格式及响应类型
└── README.md  # 本层目录说明
```

## 维护入口

需要恢复问答时先看[页面恢复说明](../../pages/ai/README.md)，再对照[后端 AI 模块](../../../../server/src/modules/ai/README.md)。
