# 错题本

按账号查询错题，支持掌握标记、相关题、重做试卷和 PDF 导出。

## 文件树

```text
wrongbook/
├── router.py    # 错题查询、详情、掌握标记、重练和导出接口
├── schemas.py   # 错题列表、详情、相关题和掌握状态响应
├── models.py    # 错题条目与知识统计
├── service.py   # 筛选、查询、重练选题及 PDF 生成
├── __init__.py  # 标记 wrongbook Python 包
└── README.md    # 本层目录说明
```

## 维护入口

改筛选或导出看 `service.py` 和 `router.py`，判分时如何记录或更新错题从[考试服务](../exam/README.md)入手。界面入口见[错题页面](../../../../client/src/pages/wrongbook/README.md)。
