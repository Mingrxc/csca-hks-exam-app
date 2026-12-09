# 前端领域模块

按业务放置请求封装和页面级状态。页面从这里调用共享传输层，模块之间通过明确的请求或数据类型衔接。

## 文件树

```text
features/
├── home/       # 首页内容、签到与学习看板
├── exam/       # 组卷、答题、历史和练习导航
├── user/       # 微信登录、资料、头像和用户看板接口
├── favorite/   # 收藏请求和列表状态
├── wrongbook/  # 错题、重做试卷和 PDF 接口
├── content/    # 首页资讯、公告和内容管理接口
├── feedback/   # 反馈提交与回执
├── admin/      # 管理权限刷新、管理接口和通用样式
├── ai/         # AI 问答请求和账号隔离的题目预填
└── README.md   # 本层目录说明
```

## 维护入口

- 学习功能看 [home](home/README.md)、[exam](exam/README.md)、[favorite](favorite/README.md) 和 [wrongbook](wrongbook/README.md)。
- 资料和运营功能看 [user](user/README.md)、[content](content/README.md)、[feedback](feedback/README.md)、[admin](admin/README.md)。
- 学习问答看 [ai](ai/README.md)。新增请求统一通过 [API 传输层](../api/README.md)。
