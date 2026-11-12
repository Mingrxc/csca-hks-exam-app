# 练习客户端

从选择考试到提交答案，这里的请求和状态逻辑由刷题相关页面调用。

## 文件树

```text
exam/
├── api.ts                # 分类、组卷、历史、提交、自评与结果请求
├── useExamNavigation.ts  # 选择本次考试类型并导航到练习
├── useAnswerSession.ts   # 保存答案、合并解析与维护可恢复进度
├── useQuestionLanguage.ts # 练习与错题重做共用的 CSCA 中英文展示切换
├── useExamDashboard.ts   # 加载刷题页学习看板
├── useExamHistory.ts     # 查询并转换已完成试卷
└── README.md             # 本层目录说明
```

## 维护入口

改组卷条件先查[组卷页面](../../pages/exam/paper.vue)和 `api.ts`。答题响应和进度更新从 `useAnswerSession.ts` 追到[考试 Store](../../stores/exam.ts)。

题目语言由 `useQuestionLanguage.ts` 选择已下发的语言版本，不改题号、用户答案或计时。缺少英文时回退中文。接口转换在 `api/contracts.ts`，解析是否可见继续由后端的提交阶段决定。
