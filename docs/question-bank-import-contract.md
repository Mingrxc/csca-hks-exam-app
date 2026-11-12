# 题库导入与应用契约

原始题库位于仓库同级的 `original_question_bank/`。`scripts/import_questions.py` 先校验全部原稿，只有没有错误时，`--apply` 才会写入数据库。内部 HSK 标识继续使用 `HKS`。

## CSCA 中英文记录

同一道题保留中英文两条完整记录，`question_id` 相同，`language` 分别为 `Chinese`、`English`，大小写固定。记录可以在同一个数组中，也可以放在不同 JSON 文件中；导入按题号和语言配对，与读取顺序无关。

| 字段 | 约定 |
| --- | --- |
| `question_id` | 同题两种语言使用相同题号，修订内容时保留题号 |
| `language` | 只接受 `Chinese` 或 `English`；已有缺少字段的记录按中文处理 |
| `stem_text`、`options[].text` | 分别填写对应语言的完整题干、公共材料和选项 |
| `analysis`、`wrong_options_analysis` | 填写对应语言的解析和错项分析 |
| `options[].key`、`answer` | 中英文使用相同选项编号、顺序和判分答案 |
| `exam_type`、`subject`、`knowledge_point`、`knowledge_module` | 使用原有分类值，中英文一致，不翻译分类标识 |
| `question_type`、`difficulty`、`response_mode`、`scoring_mode`、`max_score`、`material_id` | 同题两种语言保持一致 |
| `review_status` | 两种语言均完成内容审核，填 `content_checked` |
| `stem_image`、`stem_audio`、`options[].image` | 可按语言引用不同素材，路径仍需通过现有安全校验 |

英文记录需有对应中文记录；没有英文的中文题可以正常导入。相同题号、相同语言的冲突内容，以及答案、选项编号或分类不一致，会使整次导入停止。英文变体目前只用于 CSCA。专业中文题的英文说明仍需保留被考查的汉字、词句与原文。

例如，同一数组中可以放置下面两条记录。实际维护时继续保留题库原有的来源、科纲对应等元数据。

```json
[
  {
    "question_id": "CSCA-MATH-0001",
    "exam_type": "CSCA",
    "language": "Chinese",
    "subject": "数学",
    "knowledge_point": "集合",
    "difficulty": "easy",
    "question_type": "single",
    "stem_text": "集合 A = {1, 2}，哪个元素属于 A？",
    "options": [{"key": "A", "text": "1"}, {"key": "B", "text": "3"}],
    "answer": "A",
    "analysis": "1 是集合 A 的元素。",
    "review_status": "content_checked"
  },
  {
    "question_id": "CSCA-MATH-0001",
    "exam_type": "CSCA",
    "language": "English",
    "subject": "数学",
    "knowledge_point": "集合",
    "difficulty": "easy",
    "question_type": "single",
    "stem_text": "Given A = {1, 2}, which element belongs to A?",
    "options": [{"key": "A", "text": "1"}, {"key": "B", "text": "3"}],
    "answer": "A",
    "analysis": "1 is an element of A.",
    "review_status": "content_checked"
  }
]
```

导入后仍是一条数据库题目：中文主记录的 `bank_id` 对应源 `question_id`，英文规范化内容保存在 `questions.translations.English`，其中 `source_data` 保留完整英文原稿。两种语言共用接口整数 ID、收藏、错题、作答与使用统计，不会把题量计算两次。接口只按白名单公开语言内容，不直接下发原始 JSON。

## 字段与身份

题干、答案或知识点修订不改变同一题号的数据库身份。`--apply` 新增或更新原记录，不自动删除源文件以外的旧题，也不清除既有作答统计。

独立持久化考试版本、等级、知识模块、材料编号、作答方式、评分方式和满分。`source_data` 保存中文完整原稿，包括来源、审核状态、难度依据、评分量表、图表数值和翻译方向；`options[].image` 完整保留。

HSK 必须填写 `exam_version=HSK3.0` 和等级 `1` 至 `6` 或 `7-9`。口语与口译继续暂缓导入，原稿和素材保留。题量以当次校验报告为准。

## 组卷、语言切换与作答

- HSK 显式选择考试版本和等级；CSCA 按科目、知识模块与知识点筛选，共享材料保持完整题组。
- 日常练习返回实际可用题量。限时综合练习按配置的非口语模块配比组卷，库存不足时明确报错；配比不代表官方完整试卷。
- CSCA 答题页和错题重做页可切换题目语言，与界面语言独立。切换不重新组卷，不改已选答案和计时；缺少英文时显示中文并提示。
- 练习与考试组卷都不提前下发答案、解析、原文、可接受答案和评分要点，英文版本也遵守相同边界。练习提交后返回 `solution`，考试交卷后返回完整回顾。
- 单选核验有效选项；只有多选忽略顺序。汉字题保留字符顺序并使用明确的可接受答案。
- `written_response`、`essay`、`short_answer`、`translation` 保存原作答，正确性为 `NULL`，待用户对照参考答案与量表自评，不自动判错或加入错题本。
- 累计完成数包含开放题，正确率分母只包含自动判分题。作答保存 UTC，今日统计与打卡按北京时间划日。

## 接口与媒体

- `GET /question/catalog` 返回可用版本、等级、科目、模块、知识点与实际题数。
- `POST /question/generate-paper` 按条件组卷，题目中的 `translations.English` 是已过滤的英文展示版本。
- `POST /exam/submit` 返回练习解析及评阅状态；`POST /exam/self-review` 保存本人已提交开放题的自评分，考试须先交卷。
- `GET /question/media/{relative}` 仅提供 `HSK/_assets` 下允许的音频和图片，阻止目录穿越、题目 JSON 和 `.meta.json`。CSCA 需要图片时，应使用现有可服务的素材地址，当前媒体路由不公开 CSCA 原稿目录。

`QUESTION_BANK_ROOT` 默认指向仓库同级原始题库。`QUESTION_MEDIA_BASE_URL` 为空时使用媒体接口，填写 HTTPS 前缀时使用独立媒体托管。不要将整个题库目录公开为静态网站。

## 校验与导入

先升级数据库至当前迁移头，再在仓库根目录执行：

```powershell
python scripts/import_questions.py
python scripts/import_questions.py --apply
python scripts/import_questions.py --verify-db
python scripts/check_database_integrity.py
```

第一条只读校验原稿，不连接数据库；后续命令会写入或读取配置的数据库，运行前核对目标。题库更新使用导入工具，不需要清库重建。

结构参考由 `scripts/export_schema.py` 从 ORM 导出，初始化和结构升级使用 Alembic。`build_backend_bundle.py` 打包原题以及两种语言引用的素材，并在清单中记录实际题量。题库验证不会替代英文内容校对、音频听审或发布后的交互验收。
