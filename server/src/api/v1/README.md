# API v1

这里决定哪些领域路由对外可用，并为它们统一添加 `/api/v1` 前缀。

## 文件树

```text
v1/
├── router.py    # 注册用户、管理、题库、考试、错题、收藏、内容与反馈路由
├── __init__.py  # 将 api_router 导出给应用工厂
└── README.md    # 本层目录说明
```

## 维护入口

查某个 HTTP 路径先看 `router.py` 的模块前缀，再转到[业务模块](../../modules/README.md)。[AI 模块](../../modules/ai/README.md)保留代码，路由当前未挂载。
