# 管理页外框

管理页面用这个外框统一处理登录、加载、权限不足和失败重试。角色校验与私有数据加载由页面的领域逻辑负责。

## 文件树

```text
AdminFrame/
├── index.vue  # 组合登录外框并按权限和请求状态显示内容
└── README.md  # 本层目录说明
```

## 维护入口

改权限不足的提示或外框布局，从 `index.vue` 入手。改角色刷新或账号切换后的数据清理，看 [useAdminPage.ts](../../features/admin/useAdminPage.ts)。
