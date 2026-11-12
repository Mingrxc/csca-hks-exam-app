# 收藏客户端

维护题目收藏的请求与收藏页状态。答题时的收藏切换也走同一个 API。

## 文件树

```text
favorite/
├── api.ts           # 收藏切换与列表请求
├── useFavorites.ts  # 加载、重试及移除收藏后的列表状态
└── README.md        # 本层目录说明
```

## 维护入口

改列表状态看 `useFavorites.ts`，改展示或操作入口看[收藏页](../../pages/favorite/README.md)。
