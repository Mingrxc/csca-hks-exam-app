# 共享请求状态

让多个页面以一致的方式管理请求结果、加载和错误状态。

## 文件树

```text
composables/
├── useAsyncState.ts  # 请求结果与重置，协调并发请求和旧账号响应
└── README.md         # 本层目录说明
```

## 维护入口

新增页面查询可把领域 API 交给 `useAsyncState.ts`。请求地址和业务结果处理仍由对应领域负责。
