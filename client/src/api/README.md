# API 传输与数据转换

这里把后端 JSON 契约和微信请求能力接到前端。各业务模块自己的接口入口放在 `features/`。

## 文件树

```text
api/
├── client.ts     # API 地址、鉴权、超时、错误、媒体、上传与下载
├── contracts.ts  # API 响应类型及看板、试卷、题目、错题转换
└── README.md     # 本层目录说明
```

## 维护入口

改请求头、媒体地址或统一错误处理，从 `client.ts` 入手。GET 遇网络失败最多重试一次，401 清理会话。处理私有响应时按会话代次丢弃旧账号的数据。

普通请求沿用配置的超时；AI 请求通过 `timeoutMs` 单独设置 60 秒，给后端默认 45 秒的模型等待留出余量。POST 不自动重试。

后端返回字段变化时先核对 `contracts.ts`，再查看[所属领域的调用点](../features/README.md)。

`toQuestion()` 转换题目的 `translations.English`，包含语言版本各自的媒体地址。用户响应的 `nickname_set` 转为 Store 中的 `nicknameSet`。后台公告请求可用 `showError: false` 静默失败，鉴权与旧会话丢弃规则仍生效。
