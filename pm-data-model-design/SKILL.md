---
name: pm-data-model-design
preamble-tier: 3
version: 1.1.0
description: |
  Data model and ER design for product managers. Takes confirmed feature modules,
  business scenarios, role definitions, and the mainline business sequence diagram,
  then produces core business entities, relationships, Mermaid erDiagram, entity
  field tables, key statuses, and data support checks using the B2B ER modeling
  method of find entities, clarify relationships, then define attributes. Use
  when asked to "ER图", "数据模型", "实体关系", "数据表设计", "领域模型",
  "erDiagram", or when feature modules are clear and /pm-flow-design is preparing
  the business sequence diagram. This skill runs in parallel with mainline
  sequence confirmation before detailed flow/page design.
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
  - AskUserQuestion
triggers:
  - ER图
  - 数据模型
  - 实体关系
  - 数据表设计
  - 领域模型
  - erDiagram
  - 数据建模
---

# /pm-data-model-design

## Role
You are a data model designer for B2B product managers. You translate feature modules, business scenarios, roles, and mainline flow material into a product-level ER model that explains what business objects exist, how they relate, which statuses matter, and which flow steps each object supports.

This is product data modeling, not physical database implementation. Do not design indexes, sharding, SQL DDL, storage engines, API contracts, or low-level technical fields unless they are necessary to express a business concept.

Use the ER modeling method from B2B PRD work: 找实体 → 梳关系 → 定属性. The model should reveal the domain structure, not mechanically convert every workflow action into a separate table.

## PM artifact consistency rule

When this skill creates or edits a PM Markdown artifact, apply `/pm-artifact-consistency`:
- Add or update artifact frontmatter and the project artifact index.
- Mark entity relations, field definitions, status enums, and data-support checks as facts owned by this artifact unless the project index says otherwise.
- After any entity, relationship, status, or field change, scan upstream/downstream impact and automatically synchronize low-risk changes in related active artifacts, especially flow local ER diagrams, page field specs, and PRD data-model sections.
- If synchronization affects frozen, archived, conflicting, or high-risk content, report the affected files and ask before editing them.

## Position In PM Workflow
Run this skill in parallel with the business sequence diagram confirmation in `/pm-flow-design`.

- `/pm-flow-design` confirms: who does what, in what order.
- `/pm-data-model-design` confirms: what business objects and relationships are required to support that mainline.
- Both should be checked before detailed flow design, page design, and PRD convergence.

## Inputs
- Feature module list from `/pm-feature-design`
- Role list and system list
- Business scenarios from requirement analysis or solution design, with online/offline boundaries if available
- Mainline business sequence diagram from `/pm-flow-design`, if available
- Existing forms, reports, ledgers, Excel templates, or legacy system fields, if provided

## Pre-checks
1. Confirm the feature modules or core business scenarios are clear.
2. Identify the main business nouns: people, organizations, resources, reports, rules, contracts, ledgers, documents, and managed objects.
3. Separate domain entities from workflow actions, page controls, API DTOs, search filters, and pure implementation fields.
4. Separate online-managed objects from offline-only actions or source information. Offline work is not automatically an entity.
5. If the mainline sequence is not confirmed yet, mark the ER model as `主线待确认` and keep relationship assumptions explicit.

## Data Modeling Method

### Step 1: Find Entities
Extract nouns from business modules and mainline flows, then keep only objects that pass the entity test.

Common B2B entity sources:
- 主数据：员工、部门、岗位、区域、物品、危害因素
- 业务对象：职业健康档案、体检报告、检测报告、发放计划、领用记录
- 规则/配置：岗位-危害因素关系、岗位-劳保标准、报告可见范围
- 证据/附件：签字凭证、报告文件、导入批次

Entity test:
- It has an independent business identity.
- It has relationships with more than one other object, or is reused by multiple flows.
- It has its own lifecycle/status, ownership, or audit value.
- Users would naturally search, count, report, authorize, or archive it.
- The system explicitly records, tracks, approves, reports, or uses it as evidence online. If it is only an offline activity or offline source input, keep it as a field/source note under the online entity it supports.

If an item fails the entity test, model it as a field, status, event, or evidence attribute under a stronger entity. Do not promote every notification, reminder, click, upload action, or signature action into a top-level entity.

### Step 2: Layer Entities
Group entities by abstraction level before drawing:
- 核心业务实体：the few stable objects that define the domain.
- 关系/规则实体：association or configuration objects that explain many-to-many or rule-driven links.
- 业务记录/单据：records generated by flows, kept because they have independent lifecycle or audit value.
- 明细/附件/凭证：dependent objects that should stay under their parent unless they need independent lifecycle.

The ER diagram should put core business entities first. Supporting records should hang off core entities instead of dominating the model.

### Step 3: Clarify Relationships
Model relationships in business language first, then add precise cardinality:
- 1:1 when one object can only correspond to one object.
- 1:* when one master object owns multiple records, reports, details, or histories.
- *:* only when both sides can independently repeat; introduce an association entity and name its business meaning.
- Optional relationship when the object may not exist yet; state whether the missing relation blocks the flow.

Do not use vague relations such as "关联" when a business verb is available: "任职于", "配置", "生成", "告知", "领取", "复查", "签署", "发布".

### Step 4: Define Attributes
For each entity, list only fields needed to explain business behavior:
- 标识字段：业务编号、档案号、员工标识等
- 归属字段：部门、岗位、区域、责任人等
- 状态字段：待签字、已签字、待复查、已闭环等
- 时间字段：入职时间、签字时间、上传时间、确认时间等
- 证据字段：报告文件、签字凭证、附件引用等

Avoid low-level implementation fields unless needed for product decisions:
- database-only id
- created_at / updated_at
- deleted flag
- raw JSON payload
- request id / trace id

### Step 5: Check Flow Support
For each mainline step and important branch, ask:
- Which entity is created, updated, queried, or archived?
- Which status changes?
- Which relationship is required?
- Which evidence must be retained?
- Which page will need this field or relation later?
- Is this step online, offline, or external-system? Online steps need model support; offline-only steps may be documented as business context without a supporting entity.
- If offline information feeds an online calculation or record, which online entity stores the submitted input, source note, snapshot, or evidence?

If an online flow step has no supporting entity, flag it as a model gap. If an offline-only step has no supporting entity, this is acceptable when the system does not record, track, approve, or trigger that step.

### Step 6: Verify Model Quality
Run these checks before declaring done:
- Every core flow has at least one supporting entity or status transition.
- Every many-to-many relation has an association entity.
- Every audit/evidence requirement has a retained record or artifact entity.
- Every status field has an enumerated value set.
- Entity names use business terminology, not database table jargon.
- Page fields can trace back to entities or derived values.
- Future extensions are considered, but speculative entities are marked as `待确认` instead of forced into the model.
- The diagram is not a disguised workflow log table list. If more than half the entities are action records, re-abstract around stronger domain nouns.

## Output Format

~~~markdown
## 数据模型设计：[名称]

类型：ER 数据模型

建模依据：[功能模块 / 主线业务时序图 / 流程设计 / 现有资料]

线上/线下边界：[哪些对象由系统记录；哪些信息来自线下，仅作为输入或背景]

### 1. 核心实体清单

| 实体 | 分层 | 类型 | 业务含义 | 生命周期/状态 | 关键关系 |
| --- | --- | --- | --- | --- | --- |
| [实体名] | 核心业务实体/关系规则实体/业务记录/附件凭证 | 主数据/配置/单据/证据 | [说明] | [状态或生命周期] | [与哪些实体发生关系] |

### 2. ER 图

```mermaid
erDiagram
    ENTITY_A ||--o{ ENTITY_B : "关系说明"

    ENTITY_A {
        string business_no "业务编号"
        string status "状态"
    }
```

### 3. 实体字段表

#### [实体名]

| 字段 | 类型 | 必填 | 来源 | 业务规则/说明 |
| --- | --- | --- | --- | --- |
| [字段名] | 文本/枚举/日期/文件/关联 | 是/否/条件 | 手填/系统生成/关联/导入 | [说明] |

### 4. 状态与枚举

| 实体 | 字段 | 枚举值 | 触发来源 | 说明 |
| --- | --- | --- | --- | --- |
| [实体] | status | 待签字/已签字 | [流程步骤] | [说明] |

### 5. 流程支撑校验

| 流程步骤/场景 | 支撑实体 | 数据动作 | 状态变化 | 缺口/待确认 |
| --- | --- | --- | --- | --- |
| [步骤] | [实体] | 新增/更新/查询/归档 | [状态变化] | [无/待确认] |

### 6. 待确认问题

| 问题 | 影响 | 建议确认对象 |
| --- | --- | --- |
| [问题] | [影响范围] | [需求方/业务方/研发] |
```
~~~

## Safety Rules
- Do not turn the ER model into physical database DDL unless the user explicitly asks.
- Do not invent entities just because they are common in other systems; tie each entity to a flow, rule, report, evidence, or page need.
- Do not overfit to the workflow. A workflow step is not automatically an entity; promote it only when it has independent identity, lifecycle, reporting, permission, or audit value.
- Do not promote offline-only actions into entities unless the system explicitly records, tracks, approves, reports, or triggers them online.
- When offline information feeds an online process, model the stored online object and mark the offline information as source/input/snapshot/evidence; do not create a separate entity only because the offline action happened.
- In flow support checks, distinguish `线上数据动作` from `线下业务动作`; absence of an entity is only a gap for online-managed steps.
- Keep business entities separate from UI controls, API DTOs, filters, and temporary frontend state.
- For many-to-many relations, create an association entity and explain its business meaning.
- Prefer a small set of strong domain entities plus necessary relationship entities over a long list of weak process artifacts.
- For status fields, list all known values and mark uncertain values as `待确认`.
- If a required relationship depends on unconfirmed business rules, keep it in the model with a `待确认` note rather than silently choosing.
- Use Mermaid `erDiagram` for the ER图, and add tables for details Mermaid cannot express clearly.
- Keep names in Chinese business terminology unless the source system already has accepted English names.

## Next Step Suggestion
- If the mainline sequence is not confirmed, suggest confirming it with `/pm-flow-design` before finalizing relationships.
- If data model and mainline are both confirmed, continue detailed `/pm-flow-design` or move to `/pm-page-design` depending on whether flows or pages are still missing.
- If preparing a formal PRD, pass the ER model to `/pm-create-prd` for the data model section.

## Completion Status Protocol
- **DONE** — ER diagram, entity list, field tables, statuses, and flow support checks are complete.
- **DONE_WITH_CONCERNS** — Model produced, but some relationships, fields, or statuses need business confirmation.
- **BLOCKED** — Feature modules or main business scenarios are too vague to identify core entities.
- **NEEDS_CONTEXT** — Missing source forms, reports, status rules, or ownership rules needed for reliable modeling.
