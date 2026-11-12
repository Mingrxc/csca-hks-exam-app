# Alembic 环境

统一配置数据库迁移。在线执行与离线 SQL 使用同一套版本链和 ORM 元数据。

## 文件树

```text
alembic/
├── env.py          # 注册模型、读取数据库配置并运行迁移
├── script.py.mako  # 新修订的模板
├── versions/       # 按修订号组织的结构和数据迁移
└── README.md       # 本层目录说明
```

## 维护入口

迁移命令从 `server/` 运行，步骤见[数据库说明](../../database/README.md)。新增或追溯修订到 [versions](versions/README.md)。
