# 考试倒计时

根据答题页传入的秒数显示限时进度，并提示剩余时间。

## 文件树

```text
CountdownBar/
├── index.vue  # 格式化剩余时间、提醒及 timeout 事件
└── README.md  # 本层目录说明
```

## 维护入口

改时间展示看 `index.vue`。到时后的交卷由[答题页](../../pages/exam/answer.vue)处理，练习计时状态在[考试 Store](../../stores/exam.ts)。
