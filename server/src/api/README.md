# HTTP API 聚合

统一组织公开的 HTTP 接口版本。FastAPI 从 `src/app.py` 挂载版本路由，各领域维护各自的接口实现。

## 文件树

```text
api/
├── v1/          # /api/v1 的路由聚合与模块前缀
├── __init__.py  # 标记 api Python 包
└── README.md    # 本层目录说明
```

## 维护入口

新增接口先在领域模块定义路由，再到 [v1](v1/README.md)确认所属路由已挂载。
