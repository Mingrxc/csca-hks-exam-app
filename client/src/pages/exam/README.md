# 刷题与练习

这里覆盖从选择组卷方式到交卷回顾的完整流程。跨页答题状态由考试 Store 维护。

## 文件树

```text
exam/
├── index.vue    # 组卷方式、学习看板与复习入口
├── paper.vue    # 加载题库分类、选择条件并发起组卷
├── answer.vue   # 切题、计时、作答和提交
├── result.vue   # 自动判分、开放题自评与题目回顾
├── history.vue  # 浏览已完成试卷
└── README.md    # 本层目录说明
```

## 维护入口

- 改选题或组卷从 `paper.vue` 和[练习领域](../../features/exam/README.md)开始。
- 改答题恢复看 `answer.vue` 与[考试 Store](../../stores/README.md)。结果接口首次读取会交卷，恢复未完成练习走 Store 中保存的快照。
- `answer.vue` 的 CSCA 题目语言按钮只切换内容展示，本场后续题目沿用选择，恢复练习时一并恢复。英文缺失时显示中文提示；题目语言不跟随界面语言。
