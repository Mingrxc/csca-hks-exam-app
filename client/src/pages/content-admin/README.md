# 内容管理

管理首页内容和版本公告。主管理员负责编辑与发布，只读管理员可以查看内容。

## 文件树

```text
content-admin/
├── index.vue  # 内容列表、草稿编辑、发布和撤下
└── README.md  # 本层目录说明
```

## 维护入口

改表单或发布按钮从 `index.vue` 入手，接口在[内容领域](../../features/content/README.md)。发布草稿时由服务端确定发布时间，公开列表和详情由[关于页](../about/README.md)读取。
