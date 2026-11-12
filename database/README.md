# 数据库字段与架构说明

本文汇总“老外1点通”的数据库架构、数据表字段、关联约束、读写流程和维护入口，供开发、交接和查表使用。

整理日期为 2026-11-12，依据当前工作区的 SQLAlchemy 模型、业务服务、Alembic 迁移和 [schema.sql](schema.sql)。当前源码应用版本为 `1.6.4`，迁移头为 `0017_release_1_6_4`。本文中的字段和约束按源码描述，线上实例的实际修订、默认值和索引名称需在对应环境核对。

## 阅读索引

- [整体架构](#整体架构)
- [数据表总览](#数据表总览)
- [关联关系与删除规则](#关联关系与删除规则)
- [字段字典](#字段字典)
- [业务数据流与统计口径](#业务数据流与统计口径)
- [维护入口](#维护入口)

## 文件树

```text
database/
├── schema.sql  # 从当前 ORM 导出的 MySQL 结构参考
└── README.md   # 本层目录说明
```

本地 `backups/` 按 Git 忽略规则管理。数据库模型位于 `server/src/modules/*/models.py`，迁移位于 `server/alembic/versions/`。

## 整体架构

项目采用微信小程序前端、FastAPI 模块化单体后端和 MySQL 关系数据库。前端通过 `/api/v1` 下的接口读写数据，数据库连接、查询和事务由后端负责。

```mermaid
flowchart TD
    Client[微信小程序 uni-app / Vue 3] -->|HTTPS / JSON / JWT| Nginx[Nginx]
    Nginx --> API[FastAPI / Uvicorn]
    API --> Router[router / schemas 请求校验与权限]
    Router --> Service[service 业务规则与事务]
    Service --> ORM[SQLAlchemy / PyMySQL]
    ORM --> DB[(MySQL csca_hks_exam)]
    Source[原始题库 JSON] --> Import[Python 校验与导入工具]
    Import --> DB
    Media[题目音频 / 图片 / 用户头像] -->|文件响应| Nginx
    Migration[Alembic 迁移] --> DB
```

| 项目 | 当前实现 |
|---|---|
| 数据库 | MySQL 8.4 LTS，应用库名 `csca_hks_exam` |
| 编码 | 连接使用 `utf8mb4`，结构参考的建库排序规则为 `utf8mb4_unicode_ci` |
| 数据访问 | 同步 SQLAlchemy 2.x 和 PyMySQL，数据库路由使用同步处理函数 |
| 连接管理 | `pool_pre_ping=True`，连接回收间隔为 1800 秒 |
| 会话 | 每次请求创建会话，`autocommit=False`、`autoflush=False`，结束后关闭 |
| 写入事务 | 服务层统一提交，未处理异常由数据库依赖回滚 |
| 结构版本 | Alembic 增量迁移，`alembic_version` 记录实例修订 |
| 文件存储 | 题目图片、音频和头像保存在文件目录或媒体服务，表中保存地址或相对路径 |

连接配置来自 `MYSQL_HOST`、`MYSQL_PORT`、`MYSQL_DATABASE`、`MYSQL_USER` 和 `MYSQL_PASSWORD`。后端读取 `server/.env`、`server/.env.local` 和进程环境变量，进程环境变量优先。字段注释沿用英文，本文用中文解释业务含义。

实现入口见 [database.py](../server/src/config/database.py)、[settings.py](../server/src/config/settings.py) 和 [后端架构](../docs/backend-architecture.md)。

## 数据表总览

当前 ORM 定义 **16 张应用表、149 个字段、19 条外键**，另外由 Alembic 管理 1 张版本表。下表按业务用途分组。

| 分组 | 表名 | 字段数 | 职责 |
|---|---|---|---|
| 用户 | `users` | 16 | 微信身份、公开编号、资料、目标及累计学习数据 |
| 用户 | `user_code_counters` | 2 | 永久公开编号的事务发号计数器 |
| 用户 | `user_exam_targets` | 6 | 用户按考试类型设置的目标日期 |
| 用户 | `streak_records` | 5 | 北京时间每日签到与新答题数量 |
| 题库 | `questions` | 30 | 题目内容、语言版本、分类、素材地址、答案、评分信息及统计 |
| 学习 | `papers` | 14 | 用户生成的练习或试卷、题序和筛选条件 |
| 学习 | `answer_records` | 11 | 用户在一份试卷中对一道题的已保存作答 |
| 学习 | `wrong_book` | 11 | 每用户每题的错题与掌握状态 |
| 学习 | `knowledge_stats` | 8 | 每用户每考试每知识点的累计表现 |
| 学习 | `favorites` | 5 | 用户收藏的题目及备注 |
| 运营 | `content_items` | 13 | 首页内容、通知与版本更新公告 |
| 运营 | `announcement_displays` | 4 | 每个账号已经展示过的公告 |
| 运营 | `feedback` | 9 | 私密反馈、提交幂等键和处理状态 |
| 管理 | `admin_owner` | 4 | 唯一主管理员绑定 |
| 管理 | `admin_members` | 3 | 只读管理员成员及授权人 |
| 管理 | `admin_audit_logs` | 8 | 管理操作审计 |
| 迁移 | `alembic_version` | 1 | 当前实例已经应用的迁移修订 |

## 关联关系与删除规则

```mermaid
erDiagram
    users ||--o{ user_exam_targets : user_id
    users ||--o{ streak_records : user_id
    users ||--o{ papers : user_id
    users ||--o{ answer_records : user_id
    papers ||--o{ answer_records : paper_id
    questions ||--o{ answer_records : question_id
    users ||--o{ wrong_book : user_id
    questions ||--o{ wrong_book : question_id
    users ||--o{ knowledge_stats : user_id
    users ||--o{ favorites : user_id
    questions ||--o{ favorites : question_id
    users ||--o{ feedback : user_id
    users ||--o{ announcement_displays : user_id
    content_items ||--o{ announcement_displays : content_id
    users ||--o| admin_owner : user_id
    users ||--o| admin_members : user_id
    users ||--o{ admin_members : granted_by
    users |o--o{ admin_audit_logs : actor_user_id
    users |o--o{ admin_audit_logs : target_user_id
    papers }o..o{ questions : question_ids_JSON
```

实线对应数据库外键，`papers` 与 `questions` 的虚线对应 `question_ids` 数组中的逻辑引用。`content_items`、`user_code_counters` 和 `alembic_version` 独立保存，没有关联用户的外键。

| 子表与字段 | 引用 | 删除被引用记录时的行为 |
|---|---|---|
| `papers.user_id` | `users.id` | `CASCADE`，随用户删除 |
| `answer_records.user_id` | `users.id` | `CASCADE`，随用户删除 |
| `answer_records.paper_id` | `papers.id` | `CASCADE`，随试卷删除 |
| `answer_records.question_id` | `questions.id` | `RESTRICT`，有作答引用时阻止删除题目 |
| `wrong_book.user_id` | `users.id` | `CASCADE`，随用户删除 |
| `wrong_book.question_id` | `questions.id` | `RESTRICT`，有错题引用时阻止删除题目 |
| `knowledge_stats.user_id` | `users.id` | `CASCADE`，随用户删除 |
| `streak_records.user_id` | `users.id` | `CASCADE`，随用户删除 |
| `favorites.user_id` | `users.id` | `CASCADE`，随用户删除 |
| `favorites.question_id` | `questions.id` | `RESTRICT`，有收藏引用时阻止删除题目 |
| `user_exam_targets.user_id` | `users.id` | `CASCADE`，随用户删除 |
| `feedback.user_id` | `users.id` | `CASCADE`，随用户删除 |
| `announcement_displays.user_id` | `users.id` | `CASCADE`，随用户删除 |
| `announcement_displays.content_id` | `content_items.id` | `CASCADE`，随公告删除 |
| `admin_owner.user_id` | `users.id` | `RESTRICT`，保留主管理员绑定 |
| `admin_members.user_id` | `users.id` | `CASCADE`，随成员账号删除 |
| `admin_members.granted_by` | `users.id` | `RESTRICT`，保留授权人引用 |
| `admin_audit_logs.actor_user_id` | `users.id` | `SET NULL`，保留审计记录及编号快照 |
| `admin_audit_logs.target_user_id` | `users.id` | `SET NULL`，保留审计记录 |

用户删除还会受到主管理员和授权人引用的限制。外键分别保证用户、试卷和题目存在，答案所属用户与试卷创建者一致、题号属于该试卷等规则，由业务层和 [完整性检查脚本](../scripts/check_database_integrity.py)共同核对。

## 字段字典

下文“可空”按当前 ORM 的 `nullable` 和主键定义填写。除明确标注数据库默认外，“默认”表示 ORM 写入默认值。已有实例可能保留历史迁移设置的数据库默认值，以该实例的 `SHOW CREATE TABLE` 为准。`updated_at` 的自动刷新由 SQLAlchemy `onupdate` 实现，直接执行 SQL 时需要自行设置。

枚举中的 `HKS` 是 HSK 的历史内部标识，数据库和现有接口继续使用 `HKS`，界面显示 HSK。比例字段使用 0–100 的百分数。

### users 用户

模型见 [user/models.py](../server/src/modules/user/models.py)。`id` 作为内部关联键，`user_code` 用于公开展示，`openid` 用于微信身份识别。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 自增主键，业务表中的 `user_id` 引用此字段 |
| `user_code` | `VARCHAR(32)` | 否 | 唯一永久公开编号，例如 `lw001`，`lw000` 为主管理员预留 |
| `openid` | `VARCHAR(64)` | 否 | 当前微信应用内的唯一用户身份 |
| `unionid` | `VARCHAR(64)` | 是 | 微信跨应用身份，可由登录流程更新 |
| `nickname` | `VARCHAR(64)` | 是 | 显示昵称，默认“留学同学” |
| `nickname_set` | `BOOL` | 否 | 是否主动设置过昵称，默认 `0`；提交昵称后设为 `1`，可选择默认名称 |
| `avatar_url` | `VARCHAR(512)` | 是 | 用户头像地址 |
| `target_exam` | `ENUM('CSCA','HKS')` | 是 | 当前主目标考试，默认 `CSCA` |
| `target_date` | `DATE` | 是 | 主目标日期，兼容原目标设置 |
| `total_questions` | `INT` | 是 | 累计新作答记录数，包含开放题，默认 `0` |
| `total_objective` | `INT` | 是 | 累计自动判分题作答记录数，默认 `0` |
| `total_correct` | `INT` | 是 | 自动判分题中的正确记录数，默认 `0` |
| `streak_days` | `INT` | 是 | 最近一次维护后的连续学习天数，默认 `0` |
| `last_streak_at` | `DATE` | 是 | 最近打卡的北京时间日期 |
| `created_at` | `DATETIME` | 是 | 首次创建账号的时间，数据库默认当前时间 |
| `updated_at` | `DATETIME` | 是 | 资料或累计字段更新时间，数据库默认当前时间，ORM 更新时刷新 |

约束包括 `openid` 唯一、`user_code` 唯一索引，以及 OpenID、注册时间查询索引。角色由管理表计算。普通登录按已有 OpenID 返回原账号，首次创建账号时分配公开编号。

### user_code_counters 公开编号计数器

模型见 [user/models.py](../server/src/modules/user/models.py)，发号逻辑见 [user/codes.py](../server/src/modules/user/codes.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 主键，发号服务使用固定记录 `id=1` |
| `next_value` | `INT` | 否 | 下一个公开编号的数值部分，默认 `1` |

发号时锁定计数行，在同一事务中递增并生成 `lw` 加至少三位数字的编号。公开编号与用户整数主键分别维护，已删除账号的编号保持退役。固定计数行由迁移初始化，服务也支持首次发号时补行。

### user_exam_targets 分考试目标

模型见 [user/models.py](../server/src/modules/user/models.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 自增主键 |
| `user_id` | `INT` | 否 | 所属用户，外键引用 `users.id` |
| `exam_type` | `ENUM('CSCA','HKS')` | 否 | 目标考试类型 |
| `target_date` | `DATE` | 否 | 该考试的目标日期，清空目标时删除对应记录 |
| `created_at` | `DATETIME` | 是 | 创建时间，数据库默认当前时间 |
| `updated_at` | `DATETIME` | 是 | 更新时间，数据库默认当前时间，ORM 更新时刷新 |

`(user_id, exam_type)` 唯一，另有用户和考试类型索引。服务优先读取此表，原账号没有分考试目标记录时，回退读取 `users.target_exam` 和 `users.target_date`。

### streak_records 每日打卡

模型见 [user/models.py](../server/src/modules/user/models.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 自增主键 |
| `user_id` | `INT` | 否 | 所属用户，外键引用 `users.id` |
| `streak_date` | `DATE` | 否 | 北京时间学习日期 |
| `question_count` | `INT` | 是 | 当天新增作答记录数，默认 `0`，仅手动签到时可以为 `0` |
| `created_at` | `DATETIME` | 是 | 日记录创建时间，数据库默认当前时间 |

`(user_id, streak_date)` 唯一，另有用户和日期索引。手动签到和答题共用同一天的记录，新增作答增加题数，重复签到保持同一天只记一次。

### questions 题库

模型见 [question/models.py](../server/src/modules/question/models.py)，导入契约见 [题库契约](../docs/question-bank-import-contract.md)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 自增主键，小程序和学习记录使用的题目 ID |
| `bank_id` | `VARCHAR(96)` | 是 | 唯一稳定题号，映射原始 JSON 的 `question_id`，兼容无题号旧数据 |
| `exam_version` | `VARCHAR(24)` | 是 | 考试版本，现有 HSK 组卷要求 `HSK3.0` |
| `level` | `VARCHAR(8)` | 是 | HSK 等级，支持 `1` 至 `6`、`7-9`，CSCA 不使用 |
| `knowledge_module` | `VARCHAR(96)` | 是 | 知识模块分类 |
| `material_id` | `VARCHAR(96)` | 是 | 共用材料的题组标识，含普通索引 |
| `response_mode` | `VARCHAR(32)` | 否 | 作答方式，默认 `choice`，开放表达包括 `written_response`、`essay`、`short_answer`、`translation` |
| `scoring_mode` | `VARCHAR(40)` | 否 | 判分方式，默认 `objective`，结合题型决定自动判分或自评 |
| `max_score` | `FLOAT` | 否 | 本题满分，默认 `1`，用于试卷满分及自评范围 |
| `source_data` | `JSON` | 是 | 完整原始数据和维护元信息，仅由服务端按白名单选取可公开字段 |
| `translations` | `JSON` | 是 | 同题号的英文规范化内容及其 `source_data` 原稿，键为 `English`；接口过滤答案后下发，题目与学习记录身份不变 |
| `exam_type` | `ENUM('CSCA','HKS')` | 否 | 考试类型 |
| `subject` | `VARCHAR(32)` | 否 | 科目或考试模块，例如数学、听力、阅读 |
| `knowledge_point` | `VARCHAR(64)` | 否 | 细分知识点标签 |
| `difficulty` | `ENUM('easy','medium','hard')` | 否 | 题目难度，与 HSK 考试等级分开维护 |
| `question_type` | `ENUM('single','multi','judge','fill')` | 否 | 基础题型，分别为单选、多选、判断、填空或文字作答 |
| `stem_text` | `TEXT` | 否 | 题干文字 |
| `stem_image` | `VARCHAR(512)` | 是 | 题干图片的 URL 或素材相对路径 |
| `stem_audio` | `VARCHAR(512)` | 是 | 题干音频的 URL 或素材相对路径 |
| `options` | `JSON` | 否 | 选项数组，每项含 `key`、`text`，也可含 `image`，文字题可为空数组 |
| `answer` | `TEXT` | 否 | 标准答案或参考答案 |
| `analysis` | `TEXT` | 是 | 答案解析 |
| `wrong_options_analysis` | `JSON` | 是 | 干扰项或错误选项说明 |
| `usage_count` | `INT` | 是 | 被常规组卷服务选入试卷的累计次数，默认 `0` |
| `correct_count` | `INT` | 是 | 累计自动判分正确记录数，默认 `0` |
| `wrong_count` | `INT` | 是 | 累计自动判分错误记录数，默认 `0` |
| `wrong_rate` | `FLOAT` | 是 | 错误比例，默认 `0`，按正确和错误计数计算百分数 |
| `is_active` | `TINYINT(1)` | 是 | `1` 为可用，`0` 为停用，默认 `1` |
| `created_at` | `DATETIME` | 是 | 创建时间，数据库默认当前时间 |
| `updated_at` | `DATETIME` | 是 | 更新时间，数据库默认当前时间，ORM 更新时刷新 |

除 `bank_id` 唯一约束外，索引覆盖考试类型、科目、知识点、难度、基础题型、`(exam_version, level)`、材料标识和错误率。`oral` 与 `oral_translation` 作答方式沿用暂缓组卷规则。

接口在组卷时隐藏标准答案、解析、听力原文和评分要点，练习提交或考试交卷后按对应权限返回。`source_data` 整体保留在服务端。

### papers 试卷与练习

模型见 [question/models.py](../server/src/modules/question/models.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 自增主键 |
| `user_id` | `INT` | 否 | 创建者，外键引用 `users.id` |
| `title` | `VARCHAR(128)` | 否 | 试卷或练习标题 |
| `exam_type` | `ENUM('CSCA','HKS')` | 否 | 考试类型 |
| `strategy` | `ENUM('random','knowledge','progressive','real')` | 否 | 随机、知识点、难度递进、限时综合练习策略 |
| `question_ids` | `JSON` | 否 | 有顺序的 `questions.id` 数组，例如 `[101, 208, 309]` |
| `total_score` | `INT` | 是 | 组卷时保存的配置满分，默认 `0` |
| `time_limit` | `INT` | 是 | 时长限制，单位为分钟，默认 `0` 表示不限时 |
| `mode` | `ENUM('exam','practice')` | 是 | 考试或练习模式，默认 `practice` |
| `difficulty` | `ENUM('all','easy','medium','hard')` | 是 | 难度筛选，默认 `all` |
| `selection` | `JSON` | 是 | 考试版本、等级、科目、知识模块、知识点及请求与实际题量 |
| `is_public` | `TINYINT(1)` | 是 | 预留的公开标志，默认 `0`，实际访问还由路由权限决定 |
| `finished_at` | `DATETIME` | 是 | 首次获取结果时写入的交卷时间，空值表示尚未交卷 |
| `created_at` | `DATETIME` | 是 | 组卷时间，数据库默认当前时间 |

索引覆盖用户、考试类型和组卷策略。当前以 JSON 保存题目顺序，答案通过 `answer_records` 关联。同一份试卷的题目 ID 列表固定，题干、答案和解析在读取时查询 `questions` 当前内容。

### answer_records 作答记录

模型见 [exam/models.py](../server/src/modules/exam/models.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 自增主键 |
| `user_id` | `INT` | 否 | 作答用户，外键引用 `users.id` |
| `paper_id` | `INT` | 否 | 所属试卷，外键引用 `papers.id` |
| `question_id` | `INT` | 否 | 所属题目，外键引用 `questions.id` |
| `user_answer` | `TEXT` | 是 | 已保存的用户答案，提交接口要求有效非空文本 |
| `evaluation_status` | `VARCHAR(32)` | 否 | `objective`、`awaiting_self_review`、`self_reviewed`，默认 `objective` |
| `self_score` | `FLOAT` | 是 | 用户自评分，范围为 `0` 至本题 `max_score` |
| `is_correct` | `TINYINT(1)` | 是 | 自动判分正确为 `1`、错误为 `0`，开放题为 `NULL` |
| `time_spent` | `INT` | 是 | 客户端提交的本题耗时，单位为秒，默认 `0` |
| `wrong_reason` | `ENUM` | 是 | “知识点不会”“粗心大意”“审题错误”“时间不够”“选项混淆”“其他” |
| `created_at` | `DATETIME` | 是 | 首次保存时间，提交服务显式写入 UTC，数据库也有当前时间默认值 |

`(user_id, paper_id, question_id)` 唯一，索引覆盖用户与试卷组合、题目、判分结果和错因。同一试卷同一题再次提交时更新已有记录，保留首次保存时间。提交响应中的 `recorded_new` 由服务计算，`unanswered` 为结果接口对未提交题生成的状态。

### wrong_book 错题本

模型见 [wrongbook/models.py](../server/src/modules/wrongbook/models.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 自增主键 |
| `user_id` | `INT` | 否 | 所属用户，外键引用 `users.id` |
| `question_id` | `INT` | 否 | 错题，外键引用 `questions.id` |
| `wrong_count` | `INT` | 是 | 累计错误计数，默认 `1` |
| `correct_count` | `INT` | 是 | 该错题连续答对计数，默认 `0`，再次答错时清零 |
| `is_mastered` | `TINYINT(1)` | 是 | 掌握标记，默认 `0`，连续答对达到 3 次时置为 `1`，用户也可手动切换 |
| `first_wrong_at` | `DATETIME` | 是 | 首次错误时间，数据库默认当前时间 |
| `last_wrong_at` | `DATETIME` | 是 | 最近错误时间，新增或再次答错时更新 |
| `last_review_at` | `DATETIME` | 是 | 最近一次记录掌握操作的时间，包括达到连续答对阈值或手动切换 |
| `created_at` | `DATETIME` | 是 | 创建时间，数据库默认当前时间 |
| `updated_at` | `DATETIME` | 是 | 更新时间，数据库默认当前时间，ORM 更新时刷新 |

`(user_id, question_id)` 唯一，索引覆盖用户、题目、掌握标记和最近错误时间。开放题沿用自评流程，自动错题统计处理可判对错的题目。

### knowledge_stats 知识点统计

模型见 [wrongbook/models.py](../server/src/modules/wrongbook/models.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 自增主键 |
| `user_id` | `INT` | 否 | 所属用户，外键引用 `users.id` |
| `exam_type` | `ENUM('CSCA','HKS')` | 否 | 考试类型 |
| `knowledge_point` | `VARCHAR(64)` | 否 | 统计桶名称，当前 CSCA 使用科目名，HSK 使用题目知识点 |
| `total_answered` | `INT` | 是 | 自动判分题作答数，默认 `0` |
| `total_correct` | `INT` | 是 | 自动判分正确数，默认 `0` |
| `correct_rate` | `FLOAT` | 是 | 正确比例，默认 `0`，为 `total_correct / total_answered × 100` |
| `updated_at` | `DATETIME` | 是 | 更新时间，数据库默认当前时间，ORM 更新时刷新 |

`(user_id, exam_type, knowledge_point)` 唯一，另有 `(user_id, exam_type)` 索引。开放题作答保存到答案表，自评分不加入此表的正确率。

### favorites 收藏

模型见 [favorite/models.py](../server/src/modules/favorite/models.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 自增主键 |
| `user_id` | `INT` | 否 | 收藏用户，外键引用 `users.id` |
| `question_id` | `INT` | 否 | 收藏题目，外键引用 `questions.id` |
| `note` | `VARCHAR(256)` | 是 | 收藏备注，当前收藏切换接口只维护收藏关系 |
| `created_at` | `DATETIME` | 是 | 收藏时间，数据库默认当前时间 |

`(user_id, question_id)` 唯一，另有用户、题目和创建时间索引。取消收藏删除对应关系，收藏列表读取当前题目内容，并过滤停用题。

### content_items 内容与更新公告

模型见 [content/models.py](../server/src/modules/content/models.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 自增主键 |
| `category` | `ENUM('consulting','club','ad','notice')` | 否 | 资讯、社团、广告、通知分类 |
| `title` | `VARCHAR(128)` | 否 | 标题 |
| `summary` | `VARCHAR(255)` | 否 | 摘要 |
| `body` | `TEXT` | 否 | 正文 |
| `cover_image` | `VARCHAR(512)` | 是 | 封面图片地址 |
| `link_url` | `VARCHAR(512)` | 是 | 内容目标地址，网页是否可打开还由前端能力及平台配置决定 |
| `release_version` | `VARCHAR(24)` | 是 | 更新公告对应版本，例如 `1.6.3`，接口校验三段数字版本 |
| `published_at` | `DATETIME` | 是 | UTC 发布时间，启用且未填写时间时由保存服务填入当前 UTC |
| `sort_order` | `INT` | 是 | 排序权重，默认 `0`，普通内容按权重倒序 |
| `is_active` | `TINYINT(1)` | 是 | 启用标记，默认 `1`，内容管理界面创建草稿时显式传 `false` |
| `created_at` | `DATETIME` | 是 | 创建时间，数据库默认当前时间 |
| `updated_at` | `DATETIME` | 是 | 更新时间，数据库默认当前时间，ORM 更新时刷新 |

索引覆盖分类、排序和启用状态。更新公告同时满足 `category='notice'`、版本非空、发布时间非空、已启用且达到发布时间。普通首页内容读取版本为空的记录，兼容启用且发布时间为空的历史内容。管理员可查看草稿和未来发布内容。

### announcement_displays 公告展示记录

模型见 [content/models.py](../server/src/modules/content/models.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
| --- | --- | --- | --- |
| `id` | `INT` | 否 | 自增主键 |
| `user_id` | `INT` | 否 | 展示对象，外键引用 `users.id` |
| `content_id` | `INT` | 否 | 已展示公告，外键引用 `content_items.id` |
| `displayed_at` | `DATETIME` | 否 | UTC 展示记录时间，默认当前时间 |

`(user_id, content_id)` 唯一，`content_id` 另有索引。弹窗渲染后立即写入，不依赖用户点击底部按钮。重复通知不增加记录，换设备后按账号查询。只对有效登录账号提醒 v1.6.3 及以后的已发布公告；同一公告修改或重新启用不会重复提醒。

### feedback 私密反馈

模型见 [feedback/models.py](../server/src/modules/feedback/models.py)，分类与状态校验见 [feedback/schemas.py](../server/src/modules/feedback/schemas.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 自增主键 |
| `user_id` | `INT` | 否 | 提交者，外键引用 `users.id`，由登录身份决定 |
| `request_id` | `VARCHAR(64)` | 否 | 单个用户的一次反馈幂等键，重试使用同一值 |
| `category` | `VARCHAR(24)` | 否 | 接口允许 `question`、`bug`、`suggestion`、`other` |
| `content` | `TEXT` | 否 | 反馈正文，提交接口限制为 1–1000 字符 |
| `app_version` | `VARCHAR(24)` | 否 | 提交时的应用版本，接口要求三段数字 |
| `status` | `VARCHAR(16)` | 否 | `unread`、`read`、`resolved`，ORM 和数据库默认均为 `unread` |
| `created_at` | `DATETIME` | 否 | UTC 创建时间，由应用写入 |
| `updated_at` | `DATETIME` | 否 | UTC 更新时间，由应用写入及刷新 |

`(user_id, request_id)` 唯一，索引覆盖 `(user_id, created_at)` 和 `(status, created_at)`。相同幂等键重试会核对原内容，正文已变化时拒绝复用。普通提交返回回执，管理接口按角色提供全文读取和状态修改。

### admin_owner 主管理员

模型见 [admin/models.py](../server/src/modules/admin/models.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 固定主键 `1`，无自增，`CHECK(id = 1)` 保证至多一条 |
| `user_id` | `INT` | 否 | 唯一主管理员用户，外键引用 `users.id` |
| `is_temporary` | `BOOL` | 否 | 试用绑定标记，ORM 和数据库默认均为 `false` |
| `created_at` | `DATETIME` | 否 | 绑定创建时间，数据库默认当前时间 |

角色查询命中该绑定时得到 `owner`。正式绑定使用预留编号 `lw000`，试用绑定保留账号原编号。当前实例绑定的实际用户以数据库为准。

### admin_members 只读管理员

模型见 [admin/models.py](../server/src/modules/admin/models.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `user_id` | `INT` | 否 | 主键，无自增，引用成员的 `users.id`，一用户至多一条成员记录 |
| `granted_by` | `INT` | 否 | 授权人的 `users.id`，由主管理员操作时写入 |
| `created_at` | `DATETIME` | 否 | 授权时间，数据库默认当前时间 |

成员记录对应 `viewer`，允许查看管理数据。发布内容、处理反馈状态和管理成员由 `owner` 执行，角色由数据库绑定计算。主管理员和成员互斥由服务及完整性检查维护。

### admin_audit_logs 管理审计

模型见 [admin/models.py](../server/src/modules/admin/models.py)。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `id` | `INT` | 否 | 自增主键 |
| `actor_user_id` | `INT` | 是 | 操作者用户 ID，用户删除后置空 |
| `actor_code` | `VARCHAR(32)` | 否 | 操作时的公开编号快照，保留历史身份 |
| `action` | `VARCHAR(64)` | 否 | 操作标识，例如 `admin.grant`、`admin.revoke`、`content.update`、`feedback.status` |
| `target_user_id` | `INT` | 是 | 涉及的目标用户 ID，用户删除后置空 |
| `resource_id` | `INT` | 是 | 内容或反馈等资源 ID，含义取决于 `action`，没有资源表外键 |
| `details` | `JSON` | 是 | 操作细节，例如授权编号、发布状态或状态变更前后值 |
| `created_at` | `DATETIME` | 否 | 审计时间，数据库有当前时间默认值，审计服务显式写入 UTC |

按 `created_at` 建索引。管理写操作把审计与业务修改放在同一个事务提交，关联用户删除时仍保留审计行。

### alembic_version 迁移版本

由 Alembic 创建和管理，独立于 ORM 的 16 张应用表。

| 字段 | MySQL 类型 | 可空 | 含义与写入规则 |
|---|---|---|---|
| `version_num` | `VARCHAR(32)` | 否 | 主键，记录实例已应用的迁移修订，当前源码为单头迁移链 |

当前源码头为 `0017_release_1_6_4`，准备 v1.6.4 公告草稿，保留运营者已有的同版内容。`0016_prompts_languages` 增加昵称完成标记、题目语言版本和公告展示记录，`0015_release_1_6_3` 保留原有 v1.6.3 公告草稿准备逻辑。源码有新修订表示具备升级脚本，实例是否已应用通过 `alembic current` 核对。

## 业务数据流与统计口径

### 登录、身份和权限

微信登录以 OpenID 查找或创建 `users`，新用户通过计数器分配公开编号。后端由 JWT 取得身份，再查询对应用户。普通用户访问学习数据时，使用登录用户 ID 过滤自己的试卷、作答、错题和收藏。

管理请求每次读取 `admin_owner` 和 `admin_members` 判权，旧配置中的管理员 OpenID 白名单只保留兼容读取。操作审计保存操作者的内部 ID 与当时的公开编号。

### 题库、媒体和修订

原始题库保存在仓库同级 `original_question_bank/`，导入工具校验并转换后写入 `questions`。稳定源题号写入 `bank_id`，已有题号更新原记录，新题号插入新记录，导入不会自动删除源文件之外的旧题。每次导入会把导入题设为启用，并保留已有题目使用统计。

题目图片和音频由 `stem_image`、`stem_audio` 或 `options[].image` 引用。`source_data` 保存原稿、可接受答案、评分量表等信息，接口序列化时选择公开字段与提交后字段。文件内容、题目 JSON 与数据库记录分别维护，单独修改原始 JSON 后仍需导入目标库。

题干、答案和分类按原题号修订后，历史回顾会读取修订后的内容。原 `answer_records.is_correct` 和累计统计保持已保存结果，导入工具不自动重新判分。整题换成另一道题需要独立题号，并安排旧题退役。停用旧题还会影响未交卷试卷的提交，以及错题重做和收藏列表，更新时需结合使用中的数据处理。

### 组卷、作答和自评

组卷读取启用题，按考试、版本、等级、科目和知识点筛选，并保存 `papers` 的有序题号及选择条件。题组用 `material_id` 保持关联材料完整。`question_ids` 保存题序，题目正文在查询时读取。

提交答案先校验试卷归属、题号范围和交卷状态，再保存作答。同一用户、试卷和题目只有一条答案记录。首次作答才增加答题总数和当天新答题数，改变已有答案会更新该记录，并按判分前后差异调整正确率等聚合。答案、相关聚合和日记录由同一提交服务提交，唯一键冲突经过回滚后进行一次有限重试。

自动判分题的结果写 `is_correct=0/1`。开放题写 `is_correct=NULL` 和 `awaiting_self_review`，用户自评后写 `self_score` 与 `self_reviewed`。改变开放题答案会清空旧自评分。考试模式交卷后才允许自评，获取结果会首次写入 `finished_at`，因此“已交卷”与“所有题均已作答”需要分别统计。

### 正确率、人数和学习时长

| 指标 | 数据来源与当前口径 |
|---|---|
| 注册用户数 | `users` 记录数，表示已建立账号的人数 |
| 今日新增用户 | 北京时间今日范围内 `users.created_at` 的记录数 |
| 今日答题人数 | 今日新作答记录中的去重 `answer_records.user_id`，管理员总览使用此口径 |
| 答题总量 | `answer_records` 记录数，同一用户在同一试卷同一题的重提覆盖原记录 |
| 用户累计正确率 | 当前服务以 `total_correct / total_objective` 计算，保留旧数据分母兼容逻辑 |
| 今日正确率 | 今日已保存自动判分答案中的正确数量除以自动判分答案数量 |
| 试卷结果正确率 | 正确数量除以整份试卷的自动判分题数量，未答自动判分题也占分母 |
| 知识点正确率 | `knowledge_stats.total_correct / total_answered × 100` |
| 题目错误率 | `questions.wrong_count / (correct_count + wrong_count) × 100` |
| 试卷完成量 | `papers.finished_at` 非空的试卷数，完整答完需结合题序与答案条数判断 |
| 最近学习时间 | 管理员列表目前取用户答案记录中最大的 `created_at`，覆盖重提保留首次时间 |
| 打卡天数 | `streak_records` 的日记录，手动签到日也包含其中 |
| 作答耗时 | `answer_records.time_spent` 相加，来源为客户端提交值，精确在线时长需要另行采集 |

开放题的完成量计入累计作答，自评分独立展示。结果接口当前的 `score` 为自动判分正确率，`papers.total_score` 保存配置满分。普通页面访问和仅登录没有对应的学习事件明细，统计用户参与度时应说明使用的是答题或打卡口径。

### 打卡与时间

服务端时间处理约定为 UTC，`DATETIME` 字段本身不携带时区。写入答案、反馈、审计和发布时间时显式使用 UTC 时间，带时区的公告输入转换为 UTC。使用数据库 `NOW()` 默认值的字段依赖 MySQL 会话时区，维护实例时需要核对数据库时间配置。

“今日”和连续学习按北京时间 `UTC+8` 计算。后端先把北京时间零点转换为 UTC，再查询半开区间 `[当日零点, 次日零点)`。`streak_date`、`last_streak_at` 和目标日期保存对应的自然日期。

签到与首次答题共用日记录，先锁用户再锁日记录，重复签到保持幂等。只签到时 `question_count=0`，当天新答题时逐次增加。连续天数的对外显示还检查最后打卡日是否为今天或昨天，连续字段单独取值时需要同时看 `last_streak_at`。

时间入口见 [common/time.py](../server/src/common/time.py)，日记录逻辑见 [user/service.py](../server/src/modules/user/service.py)。

### 内容发布与反馈

公告复用 `content_items`。保存草稿即写入数据库，公开列表按启用状态和 UTC 发布时间过滤，更新公告还要求通知分类及合法版本。发布、修改、撤下和删除经过主管理员权限校验，并与审计一起提交。

反馈使用每用户唯一的 `request_id` 保证重试幂等，提交前锁定用户进行频率核对。只读管理员读取全文保持原处理状态，主管理员显式修改状态时写入审计。

## 维护入口

### 查表与调整结构

模型入口是[后端业务模块](../server/src/modules/README.md)，迁移历史见 [Alembic 修订](../server/alembic/versions/README.md)。结构变更同步更新 ORM、增加迁移，并刷新 `schema.sql` 和本文对应的字段及关系。已有迁移按其部署历史保留，新增调整继续追加修订。

激活项目已有 Python 环境，在项目根目录运行以下命令可从 ORM 刷新结构参考。该脚本写入 `database/schema.sql`。

```shell
python scripts/export_schema.py
```

### 查看与升级实例

先核对配置指向的目标数据库，并备份结构和业务数据。以下命令在 `server/` 下运行，`upgrade head` 会实际应用尚未执行的迁移。

```shell
python -m alembic current
python -m alembic heads
python -m alembic upgrade head
python -m alembic current
python -m alembic check
```

`alembic check` 比较模型与实例结构，业务引用关系另由完整性脚本核对。在项目根目录运行以下只读检查。

```shell
python scripts/check_database_integrity.py
```

检查涵盖必需表、外键、孤立记录、重复答案、答案与试卷归属、有序题号的逻辑引用、主管理员绑定一致性和管理员成员互斥。

### 更新题库

题库维护说明见[导入脚本目录](../scripts/README.md)和[题库契约](../docs/question-bank-import-contract.md)。先校验原稿，再按发布安排备份、同步题目素材和导入目标库。以下命令在项目根目录执行。

```shell
python scripts/import_questions.py
python scripts/import_questions.py --apply
python scripts/import_questions.py --verify-db
```

首条命令默认只校验和展示计划，`--apply` 会新增或更新目标库题目，`--verify-db` 只读查询库内统计。题目总量随维护变化，以当次校验和目标库查询为准。正式部署历史与备份位置见[服务器配置记录](../docs/server-configuration.md)，v1.6.4 的迁移和公告发布步骤见[发布说明](../docs/release-1.6.4.md)。
