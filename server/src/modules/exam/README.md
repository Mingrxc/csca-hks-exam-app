# 答题、判分与结算

保存已登录用户的答案，处理客观题判分、开放题自评和试卷结算。

## 文件树

```text
exam/
├── router.py    # 提交答案、自评与结果端点
├── schemas.py   # 答题、自评、判分和成绩响应契约
├── models.py    # 答题记录及同一份试卷每题的唯一约束
├── service.py   # 试卷归属校验、判分、结算和统计更新
├── __init__.py  # 标记 exam Python 包
└── README.md    # 本层目录说明
```

## 维护入口

改判分或结算规则从 `service.py` 开始。首次取结果会完成试卷，题目筛选和生成属于[题库模块](../question/README.md)。答题事务更新错题、统计与[用户学习日记录](../user/README.md)。
