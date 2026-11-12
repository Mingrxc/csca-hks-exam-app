# 内容与公告客户端

前端读取公开资讯和已发布公告，也通过这个模块调用受权限控制的内容管理接口。

## 文件树

```text
content/
├── api.ts     # 公开内容与公告读取，管理草稿、保存及删除
├── date.ts    # 格式化公告的发布日期
└── README.md  # 本层目录说明
```

## 维护入口

公告列表或详情的调用从[关于页](../../pages/about/README.md)进入。草稿和发布操作对应[内容管理页](../../pages/content-admin/README.md)。

登录后的弹窗通过 `pendingAnnouncement()` 查询当前账号尚未展示的最新公告，通过 `markAnnouncementDisplayed()` 记录展示；这两个请求不弹加载或网络错误提示，失败不影响正常使用。展示调度见[用户模块](../user/README.md)。公开列表仍可由游客浏览。
