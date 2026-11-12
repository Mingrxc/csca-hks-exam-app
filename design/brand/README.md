# 品牌资产

维护品牌图的原稿，以及预留给待接回功能的导航图标。

## 文件树

```text
brand/
├── icon-original.png  # 1254 × 1254 品牌图原稿
├── ai.png             # AI 问答标签普通态图标
├── ai-active.png      # AI 问答标签选中态图标
└── README.md          # 本层目录说明
```

## 维护入口

小程序使用 384 × 384 的[运行品牌图](../../client/src/static/brand/README.md)，供分享、“关于”和朋友圈预览读取。AI 问答重新接入标签栏时再使用这两张导航图。
