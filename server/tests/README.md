# 后端回归测试

覆盖 FastAPI 路由、业务规则、权限与迁移。数据库用例使用隔离 SQLite，题库契约用例读取仓库同级的原始题库。

## 文件树

```text
tests/
├── conftest.py                     # SQLite 会话、模型建表和 API 测试客户端
├── test_admin_center.py            # 管理角色、查询、成员和审计
├── test_ai_prompt.py               # AI 提示词、登录边界、模型请求与平台异常
├── test_api_contract.py            # HTTP 响应、错误与接口契约
├── test_auth_deps.py               # 登录依赖及未授权请求
├── test_bank_v2.py                 # 源题编号、题组、口语排除和开放题
├── test_check_in.py                # 签到、北京时间与学习日记录
├── test_dashboard_history.py       # 学习看板、已交卷历史和统计
├── test_exam_service.py            # 作答、判分、试卷归属及结算
├── test_feedback_announcements.py  # 反馈、公告权限和迁移发布行为
├── test_import_questions.py        # 原题解析与导入规则
├── test_login_strategy.py          # 微信登录、资料和用户编号迁移
├── test_question_service.py        # 题库筛选、组卷和题目响应
├── test_release_1_5_2.py           # v1.5.2 公告迁移及既有内容保留
├── test_release_1_5_3.py           # v1.5.3 公告迁移及 AI 路由状态
├── test_settings.py                # 配置读取和默认值
├── test_user_auth.py               # 微信凭证交换、JWT 与用户查找
├── test_wrongbook_service.py       # 错题、掌握状态及重练
├── __init__.py                     # 标记 tests Python 包
└── README.md                       # 本层目录说明
```

## 维护入口

在 `server/` 运行 `python -m pytest -q`。单独验证一个模块时指定对应测试文件。题库数据路径与开发验证步骤见[根目录说明](../../README.md#迁移启动与验证)。

昵称完成标记和结构迁移看 `test_login_strategy.py`，公告展示幂等与游客边界看 `test_feedback_announcements.py`。双语配对校验在 `test_import_questions.py`，英文答案过滤和重复导入保持原题身份在 `test_bank_v2.py`。
