# 微信登录页

用户主动发起微信登录的页面，也提供头像和昵称的设置入口。

## 文件树

```text
login/
├── index.vue  # 登录表单、原生资料选择和登录成功回调
└── README.md  # 本层目录说明
```

## 维护入口

改微信登录按钮或资料选择从 `index.vue` 开始。用户 Store 建立会话，[共享导航](../../shared/auth/README.md)在成功后恢复原目的页。

登录表单可填写昵称，也可留空继续。成功返回目标页后，由 [SessionPrompts](../../components/SessionPrompts/README.md) 提示尚未设置昵称的账号，允许稍后设置；登录页本身不叠加提示弹窗。
