# 前端回归测试

通过 Node.js 测试运行器加载页面和 TypeScript 源码，模拟微信接口、网络与存储。

## 文件树

```text
tests/
├── ai-chat.test.cjs                # 问答入口、账号隔离、失败重试、题目预填和超时配置
├── admin-center.test.cjs           # 管理角色、读写边界和账号切换
├── admin-format.test.cjs           # 管理日期在微信环境中的兼容性
├── check-in.test.cjs               # 签到周历、重复点击和并发响应
├── content-admin-publish.test.cjs  # 公告草稿、发布、撤下及失败恢复
├── i18n.test.cjs                   # 界面切换、语言缓存与原文保留
├── login-strategy.test.cjs         # 游客、登录恢复、头像上传和会话隔离
├── profile-nickname.test.cjs       # 昵称编辑、提交和过期响应
├── profile-support.test.cjs        # 反馈、关于、公告与版本一致性
├── question-bank.test.cjs          # 题目转换、媒体和作答交互
├── session-prompts.test.cjs        # 昵称跳过、首次挂载展示、隐藏/卸载边界、去重与断网补记
├── helpers/                        # 测试用源码加载工具
└── README.md                       # 本层目录说明
```

## 维护入口

在 `client/` 运行 `node --test tests/*.test.cjs`。改动集中在一个流程时可指定对应测试文件，或使用 [package.json](../package.json) 中的定向命令。源码加载细节见 [helpers](helpers/README.md)。
