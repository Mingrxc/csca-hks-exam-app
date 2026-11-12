# 用户客户端接口

封装用户请求，调度登录后的昵称与公告提示。用户资料与令牌分别由用户 Store 和共享会话层持有。

## 文件树

```text
user/
├── api.ts             # 微信登录、资料、头像上传、看板与签到
├── sessionPrompts.ts  # 可见页面、昵称提醒、公告展示去重和断网补记
└── README.md          # 本层目录说明
```

## 维护入口

改接口地址或参数从 `api.ts` 入手。改会话恢复与退出看 [user.ts](../../stores/user.ts) 和[共享会话](../../shared/auth/README.md)。

弹窗规则从 `sessionPrompts.ts` 开始，界面见 [SessionPrompts](../../components/SessionPrompts/README.md)。昵称稍后设置只在当前会话内跳过。公告按账号与公告 ID 去重，在实际展示时写入设备缓存并通知服务端，失败的通知留待下次会话补记；成功通知的记录不重复请求。游客与朋友圈预览不加载弹窗公告。
