# 页面状态提示

统一显示请求中的加载、空结果和错误状态，支持放在卡片里的紧凑样式。

## 文件树

```text
AppState/
├── index.vue  # 状态图标、说明文字、compact 样式与 retry 事件
└── README.md  # 本层目录说明
```

## 维护入口

改提示文案、显示密度或重试按钮，从 `index.vue` 入手。页面负责提供状态并响应 `retry`，请求过程可复用 [useAsyncState.ts](../../shared/composables/useAsyncState.ts)。
