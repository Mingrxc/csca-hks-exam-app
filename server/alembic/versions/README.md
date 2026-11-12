# 数据库迁移版本

按修订号记录数据库从初始结构到当前版本的变更。当前头是 `0017_release_1_6_4`。

## 文件树

```text
versions/
├── 0001_initial_schema.py              # 建立初始结构
├── 0002_answer_record_uniqueness.py    # 清理重复答案并增加唯一约束
├── 0003_content_favorite_ai.py         # 建立资讯内容与收藏表
├── 0004_user_exam_targets.py           # 为每种考试保存独立目标
├── 0005_english_column_comments.py     # 规范数据库字段注释
├── 0006_ownership_foreign_keys.py      # 增加用户归属和题目引用外键
├── 0007_question_bank_v2.py            # 扩展题库元数据和开放题自评
├── 0008_feedback_announcements.py      # 加入私密反馈和版本公告
├── 0009_release_1_5_2_announcement.py  # 补入 v1.5.2 公告
├── 0010_release_1_5_3_announcement.py  # 补入 v1.5.3 公告
├── 0011_login_strategy.py              # 增加永久用户编号与 v1.5.4 公告
├── 0012_admin_center.py                # 增加管理角色、操作审计和 v1.5.5 草稿
├── 0013_trial_admin_owner.py           # 标记已绑定的试用主管理员
├── 0014_release_1_5_5_announcement.py  # 定稿并安排 v1.5.5 公告
├── 0015_release_1_6_3_announcement.py  # 准备 v1.6.3 公告草稿
├── 0016_session_prompts_question_languages.py # 昵称完成标记、公告展示记录与题目语言版本
├── 0017_release_1_6_4_announcement.py  # 准备 v1.6.4 公告草稿，保留同版已有内容
└── README.md                           # 本层目录说明
```

## 维护入口

结构改动先更新 ORM，再追加修订。已部署修订保留原有 DDL 和数据操作。运行步骤见[数据库说明](../../../database/README.md)，v1.6.4 草稿发布顺序见[发布说明](../../../docs/release-1.6.4.md)。
