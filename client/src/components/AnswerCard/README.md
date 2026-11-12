# 答题卡

答题页的题号导航弹层，帮助用户定位当前题、未作答题和已标记题。

## 文件树

```text
AnswerCard/
├── index.vue  # 渲染题号状态，向答题页发出 jump 切题事件
└── README.md  # 本层目录说明
```

## 维护入口

改题号状态或点击反馈，从 `index.vue` 入手。实际题序和答案由[答题页与考试 Store](../../pages/exam/README.md)维护。
