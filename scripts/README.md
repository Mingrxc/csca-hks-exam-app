# 项目维护脚本

负责题库、数据库、部署包、运营账号和开发联调。运行涉及数据库的工具时先核对目标环境。

## 文件树

```text
scripts/
├── import_questions.py          # 校验和按源题编号导入题库
├── check_database_integrity.py  # 只读检查业务归属、重复键和外键
├── export_schema.py             # 生成数据库结构参考
├── build_backend_bundle.py      # 打包后端、迁移、题库及引用素材
├── reset_database.py            # 预览重建计划，明确执行时先备份再重建
├── bootstrap_admin_owner.py     # 预览或绑定唯一主管理员
├── assign_owner_code.py         # 单独维护保留的公开用户编号
├── manage_feedback.py           # 查询私密反馈并按指定参数更新状态
├── start_public_dev.ps1         # 通过 cloudflared 启动开发联调
├── start_public_dev.cmd         # 调用 PowerShell 联调脚本
└── README.md                    # 本层目录说明
```

## 维护入口

CSCA 中英文原稿共用题号，用 `language` 区分 `Chinese` 和 `English`；导入会合并为同一道题并校验答案与分类，格式见[题库契约](../docs/question-bank-import-contract.md)。打包包含英文版本独有的媒体引用，完整性检查同时核对公告展示记录的归属与外键。

- 从仓库根目录运行维护脚本。题库更新先运行 `python scripts/import_questions.py` 校验，确认目标库后再使用 `--apply` 写入，`--verify-db` 只读取题目计数。源格式见[题库契约](../docs/question-bank-import-contract.md)。
- 检查和导出结构分别用 `check_database_integrity.py` 和 `export_schema.py`。重建工具默认只输出计划，执行前要确认目标并备份。
- 打包产物写到仓库同级的 `deployment-artifacts/`。根环境模板会放入包内 `server/`，实际环境配置单独管理。
- 反馈工具仅在显式指定 `--mark` 与 `--to` 时更新状态。联调脚本的参数与环境变量见[网络说明](../docs/network-environments.md)。
