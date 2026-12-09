# 小程序页面

页面负责路由、界面与用户交互。`pages.json` 决定实际注册的页面和标签栏，首页、刷题和“我的”可供游客浏览。

## 文件树

```text
pages/
├── index/          # 首页、签到和练习入口
├── exam/           # 刷题、组卷、答题、成绩与历史
├── wrongbook/      # 错题列表、详情和重做
├── favorite/       # 已收藏题目列表
├── login/          # 主动微信登录
├── profile/        # 个人资料、学习目标和功能入口
├── feedback/       # 用户反馈表单
├── about/          # 品牌、版本、隐私指引与公告
├── admin/          # 管理总览、用户、反馈和成员
├── content-admin/  # 内容和公告的编辑与发布
├── ai/             # 登录后的 AI 文字问答与账号隔离历史
└── README.md       # 本层目录说明
```

## 维护入口

- 学习相关从[首页](index/README.md)、[刷题](exam/README.md)、[错题](wrongbook/README.md)和[收藏](favorite/README.md)进入。
- 用户入口见[登录](login/README.md)、[我的](profile/README.md)、[反馈](feedback/README.md)及[关于](about/README.md)。
- 运营功能见[管理中心](admin/README.md)与[内容管理](content-admin/README.md)。学习问答见 [AI 页面](ai/README.md)，底部标签直接进入，发送前需要登录。

除登录页外，注册页面挂载 `c-session-prompts` 并传入自身路由。`main.js` 的页面显示与隐藏钩子确定当前可见页，只有该页能渲染昵称或公告提示；新增页面时一起核对这一入口。组件与去重规则见 [SessionPrompts](../components/SessionPrompts/README.md)。
