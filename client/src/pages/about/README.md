# 关于与更新公告

集中展示品牌、版本、隐私保护指引和已公开的更新公告。

## 文件树

```text
about/
├── index.vue          # 品牌卡片、版本号和隐私指引入口
├── announcements.vue  # 分页读取已公开公告
├── announcement.vue   # 按编号加载并以纯文本展示公告正文
└── README.md          # 本层目录说明
```

## 维护入口

改版本展示从 `index.vue` 入手。它读取 [manifest.json](../../manifest.json) 的数字版本，展示时加 `v` 前缀，例如 `v1.6.4`。改公告发布入口看[内容管理](../content-admin/README.md)。
