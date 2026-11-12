# 首页学习看板

管理首页的学习数据和签到交互。游客也能看到按北京时间排列的周历。

## 文件树

```text
home/
├── useHomePage.ts      # 读取首页内容和看板，提交签到并保护最新状态
├── checkInCalendar.ts  # 计算北京时间日期和周一到周日的周历
└── README.md           # 本层目录说明
```

## 维护入口

改签到请求或处理响应顺序，从 `useHomePage.ts` 入手。改首页布局或按钮位置看[首页](../../pages/index/README.md)。
