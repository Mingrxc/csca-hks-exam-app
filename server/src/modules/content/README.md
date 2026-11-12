# 首页内容与版本公告

资讯和公告共用内容表。这里管理公开读取、草稿、发布时间和权限控制。

## 文件树

```text
content/
├── router.py    # 公开资讯、公告列表和详情，受保护的内容写入
├── schemas.py   # 内容编辑字段、版本格式和列表响应
├── models.py    # 内容、公告版本和 UTC 发布时间
├── service.py   # 草稿、公开过滤、保存与操作审计
├── __init__.py  # 标记 content Python 包
└── README.md    # 本层目录说明
```

## 维护入口

改可见范围或发布时间看 `service.py`。需要定稿新版本公告时查[迁移版本](../../../alembic/versions/README.md)和对应发布说明。运营发布从[内容管理页面](../../../../client/src/pages/content-admin/README.md)执行。

## 登录后的公告弹窗

`GET /content/announcements/pending` 要求有效登录，返回当前账号尚未展示的最新公告，或 `null`。起点是 v1.6.3，版本按数字比较；旧公告、草稿、撤下内容和未来发布内容不参与提醒。公开公告列表仍允许游客查看。

`POST /content/announcements/{id}/displayed` 在弹窗实际渲染后调用，不等用户点击按钮。`announcement_displays` 按用户与公告建立唯一记录，重复请求幂等。编辑或重新发布同一条公告不会再次提醒；新公告使用新记录。每个会话最多展示一条公告，后续会话继续检查尚未展示的内容。

这轮结构迁移不新增公告。前端弹窗、反馈跳转和断网补记见 [SessionPrompts](../../../../client/src/components/SessionPrompts/README.md)。
