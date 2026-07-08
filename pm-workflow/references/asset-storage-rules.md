# PM Asset Storage Rules

## 核心原则

- skill 目录只存能力，不存业务产物。
- `~/.gstack/`、临时目录、skill 目录都不能作为正式过程资产存放位置。
- **任务制组织**：每个 PM 任务一个文件夹，文件夹内按编号 00-08 存放各阶段产物。
- 未确认或当前轮临时草稿，写入 `E:/claude-code/session/pm-assets/<task-slug>/`。
- 已确认的正式资产，目标位置是 `E:/claude-code/项目开发/<项目名>/<模块名>/pm/<YYYY-MM-DD_任务简述>/`。
- 写入项目正式资产目录前，必须先确认路径，不能自行假定归档位置。

## 任务制目录结构

```text
项目开发/<项目名>/<模块名>/pm/
  <YYYY-MM-DD_任务简述>/
    00-需求分析.md
    01-解决方案.md
    02-功能设计.md
    03-流程设计.md
    04-页面设计.md
    05-原型方案.md
    06-PRD.md
    07-PRD审查.md
    08-设计审查.md
```

示例：

```text
项目开发/浙能/AI视频报警/pm/
  2026-05-18_首次需求分析/
    00-需求分析.md
    01-解决方案.md
    ...
```

## 编号与阶段映射

| 编号 | 阶段名称 | 对应 pm-* skill |
|------|---------|----------------|
| 00 | 需求分析 | pm-requirement-analysis |
| 01 | 解决方案 | pm-find-solution |
| 02 | 功能设计 | pm-feature-design |
| 03 | 流程设计 | pm-flow-design |
| 04 | 页面设计 | pm-page-design |
| 05 | 原型方案 | pm-build-prototype |
| 06 | PRD | pm-create-prd |
| 07 | PRD审查 | pm-check-prd |
| 08 | 设计审查 | pm-design-heuristic-review |
| .pm | 产物索引 | pm-artifact-consistency |

注：方法模板独立于具体任务，不进入任务文件夹。放在 `pm/` 根级或 skill 目录自身。

## 产物索引

跨文件一致性索引默认放在任务文件夹下的 `.pm/artifact-index.yml`。

如果当前环境不适合创建隐藏目录，可以退化为 `00-产物索引.md`，但仍应保持同样的事实源、上下游、同步触发字段。

## 草稿 vs 正式

- **草稿（临时）**：`E:/claude-code/session/pm-assets/<task-slug>/NN-阶段名.md`
- **正式（归档）**：`E:/claude-code/项目开发/<项目名>/<模块名>/pm/<YYYY-MM-DD_任务简述>/NN-阶段名.md`

草稿区按任务组织（不是按阶段），便于一个任务的多个阶段文件集中管理。确认后整体迁移到正式目录。

## 命名规则

- **任务文件夹**：`YYYY-MM-DD_任务简述`（日期在前保证时间可排序）
- **阶段文件**：`NN-阶段名.md`（NN 为 00-08 编号）

## 执行规则

1. 新任务开始时，先在 `session/pm-assets/<task-slug>/` 下写草稿。
2. 草稿经用户确认后，迁移到 `项目开发/<项目名>/<模块名>/pm/<YYYY-MM-DD_任务简述>/`。
3. 写入正式目录前，必须向用户确认目标路径。
4. 如果输出只是过程讨论，不必强制写文件。
5. 如果写文件，在回复里明确说明写到了哪里。
