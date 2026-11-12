# 前端业务类型

页面、Store 和领域模块共享的业务模型。

## 文件树

```text
types/
├── exam.ts       # 题目、考试配置、试卷与成绩
├── user.ts       # 用户学习看板、签到与考试目标
├── wrongbook.ts  # 错题条目、详情及相关题
└── README.md     # 本层目录说明
```

## 维护入口

后端字段变化先看 [contracts.ts](../api/contracts.ts) 的响应结构和转换，再确认这里的业务类型。
