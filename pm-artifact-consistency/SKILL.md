---
name: pm-artifact-consistency
description: Keep PM artifact files globally consistent by adding artifact metadata, maintaining a project artifact index, scanning upstream/downstream impact after changes, and synchronizing related PM files. Use when creating or editing PM artifacts such as requirement analysis, feature design, business sequence diagrams, flow design, data model design, page design, PRD drafts, PRD reviews, or when the user asks to keep related files synchronized after a change.
---

# PM Artifact Consistency

Use this skill as the cross-file consistency layer for PM work. Its job is to make a change propagate through the PM artifact set without forcing the user to manually remember every related file.

## Core Idea

Treat PM documents as a compiled knowledge system:

- Raw sources are immutable evidence.
- PM artifacts are derived views.
- The artifact index records ownership, dependencies, and sync triggers.
- A change must either synchronize affected downstream files or explicitly report why it was not synchronized.

## When Producing A PM Artifact

Add or update a lightweight YAML frontmatter block at the top of the Markdown file unless the file is an immutable raw source:

```yaml
---
artifact_id: flow-design
artifact_type: 流程设计
lifecycle: active
owner_skill: pm-flow-design
source_of_truth_for:
  - 分支异常
  - 提示语
  - 线上线下边界
depends_on:
  upstream:
    - 02-业务时序图.md
    - 07-数据模型设计.md
  downstream:
    - 05-需求澄清清单.md
    - PRD.md
sync_triggers:
  - flow_order
  - entity_relation
  - status_enum
  - online_offline_boundary
---
```

Keep frontmatter small. Store broad dependency rules in the project index, not in every file.

## Project Artifact Index

If the PM folder has no index, create `.pm/artifact-index.yml` in the PM artifact root. If `.pm/` is not suitable for the folder, create `00-产物索引.md` with the same sections.

The index should define:

```yaml
project: 项目名称
artifact_root: .
source_policy:
  raw_sources: immutable
  active_artifacts: synchronized
  archived_artifacts: report_only
facts:
  flow_order:
    source: 02-业务时序图.md
    downstream:
      - 03-流程设计.md
      - PRD.md
  entity_relation:
    source: 07-数据模型设计.md
    downstream:
      - 03-流程设计.md
      - PRD.md
  branch_exception:
    source: 03-流程设计.md
    downstream:
      - 05-需求澄清清单.md
      - PRD.md
  online_offline_boundary:
    source: 03-流程设计.md
    downstream:
      - 05-需求澄清清单.md
      - 07-数据模型设计.md
      - PRD.md
```

Do not use the double links as the only source of truth. The index is primary; file frontmatter is a local routing cache.

## Change Workflow

1. Identify the changed artifact and changed fact type, such as `flow_order`, `entity_relation`, `status_enum`, `prompt_text`, or `online_offline_boundary`.
2. Read `.pm/artifact-index.yml` or `00-产物索引.md` if present.
3. Run `scripts/impact_scan.py --root <pm-folder> --changed <changed-file>` when a filesystem scan is useful.
4. Inspect candidate files from both the index and the scan.
5. Apply low-risk synchronization directly.
6. Stop and ask the user only for high-risk changes.
7. Report what was synchronized and what still needs confirmation.

## Hook Stability Gate

This skill cannot force the runtime to call it like a shell hook. Stability comes from three layers:

1. Each PM skill must declare a `PM artifact consistency rule`.
2. `/pm-workflow` must route explicit cross-file synchronization requests to this skill.
3. Release checks must run `scripts/check_hooks.py --root <pm-workflow-skills-root>` before publishing PM skill changes.

If `check_hooks.py` reports a missing hook, fix the affected skill before release.

## Auto-Sync Policy

Auto-sync without asking when all are true:

- The affected file is `active` or has no lifecycle marker.
- The change is a direct terminology, role name, status label, prompt text, online/offline boundary, or local ER subset alignment.
- The source of truth is clear.
- The update does not alter scope, responsibility, legal/compliance meaning, or PRD final decisions.

Ask before syncing when any are true:

- The target is `frozen` or `archived`.
- Two source-of-truth artifacts conflict.
- The change adds or removes a business capability, entity, role, approval, liability, evidence requirement, or compliance obligation.
- The update would rewrite a PRD decision that appears already confirmed.
- The scan finds likely impact but no clear replacement wording.

## Fact Ownership Defaults

| Fact type | Source of truth | Common downstream |
| --- | --- | --- |
| 原始业务事实 | 原文提取/原始材料 | 全部 PM 产物 |
| 主线流程顺序 | 业务时序图 | 流程设计、PRD |
| 实体、关系、状态枚举 | 数据模型设计 | 流程设计局部 ER、页面设计、PRD |
| 分支异常、提示语、线上线下边界 | 流程设计 | 需求澄清、页面设计、数据模型、PRD |
| 页面字段、交互状态 | 页面设计 | 原型、PRD |
| 待确认问题 | 需求澄清清单 | PRD、会议澄清材料 |
| 最终交付口径 | PRD | 评审材料、研发说明 |

If a project defines a different ownership map in the index, follow the project index.

## Output Requirements

After a sync pass, output:

```markdown
## 一致性同步结果

已同步：
- [文件]：[同步内容]

无需同步：
- [文件]：[原因]

需确认：
- [文件]：[问题 / 冲突 / 风险]
```

Keep the report short. The user cares about whether the drift was handled, not the mechanics of every search.

## Safety Rules

- Never modify raw source files unless the user explicitly asks.
- Do not update archived files automatically; report drift instead.
- Do not use weak document-level dependency alone when a fact-level trigger is available.
- Do not hide partial sync. If any affected file was not updated, state why.
- Prefer exact, local updates over broad rewrites.
- Preserve existing document structure unless the sync requires a small local adjustment.
- If no index exists, create the smallest useful index before making broad cross-file edits.
