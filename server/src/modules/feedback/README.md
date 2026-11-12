# 私密用户反馈

登录用户提交反馈后取得回执。反馈详情与处理状态由具备权限的管理员查看或更新。

## 文件树

```text
feedback/
├── router.py    # 用户提交与受保护的管理读写接口
├── schemas.py   # 反馈类别、正文、重试编号和回执结构
├── models.py    # 反馈、用户归属、请求编号和状态
├── service.py   # 幂等校验、频率限制、查询及状态更新
├── __init__.py  # 标记 feedback Python 包
└── README.md    # 本层目录说明
```

## 维护入口

改频率或重试规则从 `service.py` 入手，改字段看 `schemas.py`。用户页面及草稿见[反馈页](../../../../client/src/pages/feedback/README.md)。
