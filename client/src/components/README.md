# 公用组件

跨页面复用的 Vue 组件集中在这里。大多数通过 `pages.json` 的 easycom 配置注册，朋友圈预览由首页直接引用。

## 文件树

```text
components/
├── AdminFrame/       # 管理页登录、权限和请求状态外框
├── AdminPager/       # 管理列表的翻页操作
├── AnswerCard/       # 题号、作答及标记状态弹层
├── AppState/         # 加载、空结果、错误和重试
├── AuthFrame/        # 私有页面的登录入口与内容边界
├── CountdownBar/     # 限时考试倒计时
├── QuestionItem/     # 题干、材料、作答控件和结果展示
├── SessionPrompts/   # 登录后的可跳过昵称设置与公告弹窗
├── TimelinePreview/  # 朋友圈场景下的静态首页
└── README.md         # 本层目录说明
```

## 维护入口

- 答题共用 [QuestionItem](QuestionItem/README.md)、[AnswerCard](AnswerCard/README.md) 和 [CountdownBar](CountdownBar/README.md)。
- 页面状态看 [AppState](AppState/README.md) 与 [AuthFrame](AuthFrame/README.md)。管理页布局和分页看 [AdminFrame](AdminFrame/README.md) 与 [AdminPager](AdminPager/README.md)。
- 登录后的昵称与公告提示看 [SessionPrompts](SessionPrompts/README.md)，新增注册页面时同步挂载并传入该页路由。
- 朋友圈样式改 [TimelinePreview](TimelinePreview/README.md)，再核对[首页的场景判断](../pages/index/README.md)。
