# 教学工作量管理系统 v2

这是“教学工作量管理系统”的第二个版本，采用 **Flask + SQLite + Jinja2 + pytest**，与第一版相比增加了：

- 工作量审核流程：草稿 → 待审核 → 已通过 / 已退回
- 审核记录 `approval_log`
- 统计只计算“已通过”的记录
- CSV 导出
- 自动化测试
- GitHub Actions 持续集成
- 配置管理文档

## 1. 功能

| 模块 | 功能 |
|---|---|
| 教师管理 | 新增、编辑、删除、搜索教师 |
| 课程管理 | 新增、编辑、删除、搜索课程 |
| 工作量录入 | 教师 + 课程 + 学期 + 班级 + 学时 + 系数 |
| 审核流程 | 提交、通过、退回、审核记录 |
| 统计汇总 | 按教师、学期、课程汇总；只统计已通过记录 |
| 导出 | 按教师汇总导出 CSV |

折算规则：

```text
折算工作量 = 授课学时 × 工作量系数
```

## 2. 技术栈

```text
Python 3.10+
Flask 3.x
SQLite
Jinja2
pytest
```

## 3. 快速开始

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

访问：

```text
http://127.0.0.1:5000
```

首次启动会自动创建 `instance/workload_v2.db` 并导入示例数据。

重置数据：

```text
停止服务 → 删除 instance/workload_v2.db → 重新启动
```

## 4. 测试

```bash
python -m pytest -q
```

当前测试覆盖：

- 页面可访问性
- 教师新增与重复工号校验
- 课程新增与学分校验
- 工作量创建与提交
- 审核通过、退回、重新提交
- CSV 导出

## 5. 目录结构

```text
workload-v2/
├─ app.py
├─ config.py
├─ requirements.txt
├─ workload_app/
│  ├─ __init__.py
│  ├─ db.py
│  ├─ repository.py
│  ├─ schema.sql
│  ├─ seed.sql
│  ├─ blueprints/
│  │  ├─ catalog.py
│  │  ├─ workloads.py
│  │  ├─ approvals.py
│  │  └─ stats.py
│  ├─ templates/
│  └─ static/
├─ tests/
├─ docs/
└─ .github/workflows/ci.yml
```

## 6. 三人分工建议

| 成员 | 负责内容 | 分支 |
|---|---|---|
| 成员1 | 任务1～5、变更控制、最终集成 | `feature/change-control` |
| 成员2 | 配置管理计划、配置项、文档 | `feature/config-docs` |
| 成员3 | 配置审计、状态报告、发布、CI | `feature/release-audit` |

分支模型：

```text
main        可交付
develop     日常集成
feature/*   单人或单模块开发
```

合并流程：

```bash
git switch develop
git pull origin develop
git switch -c feature/config-docs
# 新增/修改文档
git add .
git commit -m "docs(config): 添加配置管理计划"
git push -u origin feature/config-docs
# 在 GitHub 发起 PR，评审后合并到 develop
```

## 7. 配置管理

配置管理相关文档在 `docs/`：

```text
配置管理计划.md
配置项清单.csv
变更申请单-CR001.md
配置状态报告.md
配置审计检查表.md
```

## 8. 许可证

MIT License
