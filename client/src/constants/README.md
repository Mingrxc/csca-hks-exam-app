# 共享常量

集中保存跨页面使用的考试标签、品牌信息和分享规则。

## 文件树

```text
constants/
├── brand.ts   # 应用名称、简介、品牌图片和从 manifest 读取的版本
├── exam.ts    # 考试显示名、组卷策略、题型和筛选选项
├── share.ts   # 好友与朋友圈的分享配置及预览场景判断
└── README.md  # 本层目录说明
```

## 维护入口

改版本值编辑 [manifest.json](../manifest.json)，品牌模块从中读取。调整 HSK 的显示文案走 `exam.ts`，接口枚举仍用 `HKS`。
