# 题目收藏

按登录用户查询题目收藏与收藏状态，并处理收藏切换。

## 文件树

```text
favorite/
├── router.py    # 列表、状态、切换和数量接口
├── schemas.py   # 收藏条目、状态与请求字段
├── models.py    # 收藏关联及用户与题目的唯一约束
├── service.py   # 查询收藏和事务化切换
├── __init__.py  # 标记 favorite Python 包
└── README.md    # 本层目录说明
```

## 维护入口

改收藏行为先看 `service.py`，前端使用 [收藏领域](../../../../client/src/features/favorite/README.md) 对接。
