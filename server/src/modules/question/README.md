# 题库与组卷

提供题库目录、可用题目与媒体，按选题规则生成试卷，并查询已交卷记录。

## 文件树

```text
question/
├── router.py    # 题库目录、媒体、题目、组卷和历史接口
├── schemas.py   # 筛选条件、题目、试卷和历史响应
├── models.py    # 原题标识、题目素材、答案和试卷的有序题号
├── service.py   # 分类查询、完整题组抽题和作答阶段的答案过滤
├── bank.py      # 题库级别、练习规则、媒体地址与文件校验
├── __init__.py  # 标记 question Python 包
└── README.md    # 本层目录说明
```

## 维护入口

改组卷从 `service.py` 开始，改媒体或限时练习规则看 `bank.py`。题库原稿格式见[导入契约](../../../../docs/question-bank-import-contract.md)，作答与自评见[考试模块](../exam/README.md)。

CSCA 中英文原稿按同一 `question_id` 配对，数据库仍保留一条题目，中文作为主内容，英文放在 `translations`。序列化按白名单下发语言版本，两种语言共用题目 ID 和判分答案。未提交时，所有语言都隐藏答案、解析和评分要点；修改字段时一起检查这个边界。
