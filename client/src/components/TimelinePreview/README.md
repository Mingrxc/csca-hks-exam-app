# 朋友圈预览

首页在朋友圈预览场景使用的静态内容。应用在这个场景跳过会话恢复和学习数据加载。

## 文件树

```text
TimelinePreview/
├── index.vue  # 朋友圈预览布局、品牌图和功能简介
└── README.md  # 本层目录说明
```

## 维护入口

改预览内容看 `index.vue`，场景判断和分享配置看 [share.ts](../../constants/share.ts)。
