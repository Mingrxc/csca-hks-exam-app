# 后端配置

应用、迁移和维护脚本使用同一套环境变量和数据库连接定义。

## 文件树

```text
config/
├── settings.py  # 读取环境变量及 .env、.env.local，定义默认值
├── database.py  # 创建 PyMySQL 连接、ORM 基类和数据库会话
├── __init__.py  # 标记 config Python 包
└── README.md    # 本层目录说明
```

## 维护入口

加环境变量从 `settings.py` 入手，同步核对[环境模板](../../../.env.example)和[配置说明](../../../README.md#后端)。调整连接或会话生命周期看 `database.py`。
