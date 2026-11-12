# 错题复习

从错题筛选、查看解析到重做试卷。列表与详情按当前账号加载。

## 文件树

```text
wrongbook/
├── index.vue   # 筛选错题、导出 PDF 和进入重练
├── detail.vue  # 展示错因、解析及相关题，切换掌握状态
├── redo.vue    # 创建错题练习，保存答案后进入成绩页
└── README.md   # 本层目录说明
```

## 维护入口

`redo.vue` 与正常练习共用 `useQuestionLanguage.ts`，CSCA 错题可切换中英文；已选答案、错题身份和计时保持连续。

改筛选或导出先看 `index.vue`，改错题状态看 `detail.vue`。请求在[错题本接口](../../features/wrongbook/README.md)。
