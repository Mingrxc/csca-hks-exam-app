# 通用辅助函数

存放无需知道页面、账号和 API 状态的辅助函数。

## 文件树

```text
utils/
├── index.ts   # 将倒计时秒数格式化为 MM:SS
└── README.md  # 本层目录说明
```

## 维护入口

倒计时使用 [CountdownBar](../components/CountdownBar/README.md) 调用这里的 `formatTime`。签到与公告的日期规则在各自领域模块维护。
