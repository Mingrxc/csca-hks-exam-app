# 标签栏图标

“首页”“刷题”“AI问答”和“我的”各有普通态和选中态图标。

## 文件树

```text
tabbar/
├── home.png            # 首页普通态
├── home-active.png     # 首页选中态
├── exam.png            # 刷题普通态
├── exam-active.png     # 刷题选中态
├── ai.png              # AI 问答普通态
├── ai-active.png       # AI 问答选中态
├── profile.png         # 我的普通态
├── profile-active.png  # 我的选中态
└── README.md           # 本层目录说明
```

## 维护入口

图标注册在 [pages.json](../../pages.json) 中。`iconPath` 对应普通态，`selectedIconPath` 对应选中态，换图时一起核对两种状态。
