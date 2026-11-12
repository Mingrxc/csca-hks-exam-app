# 运行品牌图

这张图在小程序中用于“关于”、分享和朋友圈预览。

## 文件树

```text
brand/
├── icon.png   # 通过 APP_ICON_PATH 引用的品牌图
└── README.md  # 本层目录说明
```

## 维护入口

替换图片后核对 [brand.ts](../../constants/brand.ts) 的路径与微信包大小。需要调整原稿时看[设计资产](../../../../design/brand/README.md)。
