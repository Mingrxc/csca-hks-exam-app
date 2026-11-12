# 全局样式

跨页面使用的配色、排版、间距与基础布局集中维护在这里。

## 文件树

```text
styles/
├── app.scss   # 全局设计变量和页面基础类，由 App.vue 引入
└── README.md  # 本层目录说明
```

## 维护入口

改页面共用样式从 `app.scss` 入手。控件的 Sass 变量覆盖在 [uni.scss](../../uni.scss)，组件特有样式留在对应 Vue 文件中。
