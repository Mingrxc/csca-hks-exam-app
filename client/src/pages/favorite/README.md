# 收藏题目

登录后浏览已收藏的题目，可在列表取消收藏并在请求失败时重试。

## 文件树

```text
favorite/
├── index.vue  # 收藏列表、空结果提示和取消操作
└── README.md  # 本层目录说明
```

## 维护入口

改页面交互从 `index.vue` 入手。列表状态与收藏请求见[收藏领域](../../features/favorite/README.md)。
