# 后端业务模块

按业务维护路由、请求响应模型、数据表和事务逻辑。HTTP 参数与鉴权在 `router.py`，数据契约在 `schemas.py`，ORM 在 `models.py`，业务规则在 `service.py`。

## 文件树

```text
modules/
├── user/        # 微信登录、资料、看板和签到
├── question/    # 题库、目录、媒体、组卷与历史
├── exam/        # 保存答案、判分、自评与成绩
├── wrongbook/   # 错题、掌握标记、重做与 PDF
├── favorite/    # 收藏查询和切换
├── content/     # 资讯、公告、草稿与公开规则
├── feedback/    # 私密反馈、重试和处理状态
├── admin/       # 管理角色、用户查询和审计
├── ai/          # 鉴权后的 AI 文字问答与模型调用
├── __init__.py  # 标记 modules Python 包
└── README.md    # 本层目录说明
```

## 维护入口

- 学习功能从 [question](question/README.md)、[exam](exam/README.md)、[wrongbook](wrongbook/README.md)和 [favorite](favorite/README.md) 查起。
- 用户与运营功能见 [user](user/README.md)、[content](content/README.md)、[feedback](feedback/README.md) 和 [admin](admin/README.md)。学习问答见 [ai](ai/README.md)。
