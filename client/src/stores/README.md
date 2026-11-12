# 跨页状态

Pinia Store 保存跨页面持续使用的用户资料与答题状态。单个页面的查询和加载状态由领域模块处理。

## 文件树

```text
stores/
├── user.ts    # 已验证的用户资料、管理角色和账号级考试偏好
├── exam.ts    # 当前试卷、题号、答案、计时和可恢复的练习快照
└── README.md  # 本层目录说明
```

## 维护入口

用户资料中的 `nicknameSet` 对应服务端主动设置标记。`exam.ts` 的 `questionLanguage` 随练习快照恢复，旧快照缺少该字段时按中文处理，新练习重置为中文。

改会话令牌去[共享会话层](../shared/auth/README.md)。改练习恢复看 `exam.ts`，快照按内部用户编号隔离。题目提交和解析更新从[练习领域](../features/exam/README.md)追踪。
