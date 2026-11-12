# FastAPI 服务

后端提供小程序的账号、题库、考试与管理接口。应用和迁移从此目录加载环境配置，业务源码与测试分开维护。

## 文件树

```text
server/
├── main.py           # Uvicorn 应用入口
├── requirements.txt  # Python 运行与测试依赖
├── src/              # 应用工厂、API 聚合、业务模块与基础设施
├── alembic.ini       # Alembic 迁移与日志设置
├── alembic/          # 迁移环境与版本链
├── pytest.ini        # 隔离测试产物目录与 pytest 选项
├── tests/            # 服务、路由、权限和迁移测试
└── README.md         # 本层目录说明
```

## 维护入口

- 从 `main.py` 启动服务，具体接口从[后端源码](src/README.md)找入口。环境配置与启动命令见[根目录说明](../README.md#开发环境)。
- 调整数据库结构时查[迁移环境](alembic/README.md)和对应 ORM。运行检查时到[后端测试](tests/README.md)选择用例。
