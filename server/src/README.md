# 后端源码

从应用创建到业务事务都在这里。路由把请求分给领域模块，共享配置提供数据库会话，基础层处理鉴权和统一响应。

## 文件树

```text
src/
├── app.py       # 创建 FastAPI 应用，注册中间件、路由和健康接口
├── api/         # 聚合对外 HTTP 路由
├── modules/     # 分领域维护 HTTP 接口、数据契约和业务
├── config/      # 环境变量、ORM 基类、数据库连接与会话
├── common/      # JWT、鉴权依赖、异常、响应和时间规则
├── __init__.py  # 标记 src Python 包
└── README.md    # 本层目录说明
```

## 维护入口

- 改请求入口或错误响应，先看 `app.py`、[API 聚合](api/README.md)和[共享基础](common/README.md)。
- 改业务从[领域模块](modules/README.md)定位。数据库会话及环境变量入口见[配置](config/README.md)。
