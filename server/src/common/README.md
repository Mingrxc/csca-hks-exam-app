# 后端共享基础

服务间共用的身份验证、HTTP 响应、请求追踪和时间规则在这里维护。

## 文件树

```text
common/
├── auth.py             # 签发和解析 JWT
├── deps.py             # 路由依赖，核对用户、管理员与主管理员身份
├── exceptions.py       # 应用异常及 HTTP 错误归一化
├── request_context.py  # 生成并传递请求 ID
├── response.py         # JSON 响应结构和成功、失败封装
├── time.py             # UTC 时间与北京时间学习日边界
├── __init__.py         # 标记 common Python 包
└── README.md           # 本层目录说明
```

## 维护入口

改认证入口看 `auth.py` 和 `deps.py`，改请求 ID 与错误响应看 `request_context.py`、`exceptions.py` 和 `response.py`。签到与学习统计采用同一套 `time.py` 边界。
