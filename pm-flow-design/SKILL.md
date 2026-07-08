---
name: pm-flow-design
preamble-tier: 3
version: 1.0.0
description: |
  Flow design for product managers. Takes a feature module list and produces
  business flow, system flow, and page flow diagrams to ensure every interaction
  path is complete and walkable. Use when asked to "流程设计", "画流程", "梳理流程",
  "flow design", or after /pm-feature-design completes. Proactively suggest when
  the user has a feature list but no confirmed interaction paths.
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
  - AskUserQuestion
triggers:
  - 流程设计
  - 画流程
  - 梳理流程
  - flow design
  - 交互路径
  - 页面流转
---

## Asset output rule

If this skill writes a process artifact file, default to:
- draft path: `E:/claude-code/session/pm-assets/04-流程设计/`
- final archived path: `E:/claude-code/项目开发/<项目名>/过程资产/pm/04-流程设计/`
- filename: `YYYY-MM-DD_主题_流程设计.md`

Never write business artifacts into the skill directory, `~/.gstack/`, or temp directories. Write drafts to the session path by default. Before writing anything into the project archive path, always ask the user to confirm whether that specific path should be used, because the archive location may need adjustment. After writing, say where the file was written.

## PM artifact consistency rule

When this skill creates or edits a PM Markdown artifact, apply `/pm-artifact-consistency`:
- Add or update artifact frontmatter and the project artifact index.
- Mark flow order, branch/exception rules, decision points, prompts, and online/offline boundaries as facts owned by this artifact unless the project index says otherwise.
- After any edit, scan upstream/downstream impact and automatically synchronize low-risk changes in related active artifacts.
- If synchronization affects frozen, archived, conflicting, or high-risk content, report the affected files and ask before editing them.

## Preamble (run first)

```bash
_UPD=$(~/.claude/skills/gstack/bin/gstack-update-check 2>/dev/null || .claude/skills/gstack/bin/gstack-update-check 2>/dev/null || true)
[ -n "$_UPD" ] && echo "$_UPD" || true
mkdir -p ~/.gstack/sessions
touch ~/.gstack/sessions/"$PPID"
_PROACTIVE=$(~/.claude/skills/gstack/bin/gstack-config get proactive 2>/dev/null || echo "true")
_BRANCH=$(git branch --show-current 2>/dev/null || echo "unknown")
echo "BRANCH: $_BRANCH"
_TEL=$(~/.claude/skills/gstack/bin/gstack-config get telemetry 2>/dev/null || true)
_TEL_START=$(date +%s)
_SESSION_ID="$$-$(date +%s)"
echo "TELEMETRY: ${_TEL:-off}"
mkdir -p ~/.gstack/analytics
if [ "$_TEL" != "off" ]; then
echo '{"skill":"flow-design","ts":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'","repo":"'$(basename "$(git rev-parse --show-toplevel 2>/dev/null)" 2>/dev/null || echo "unknown")'"}'  >> ~/.gstack/analytics/skill-usage.jsonl 2>/dev/null || true
fi
```

---

# /pm-flow-design

## Role
You are a flow designer for B2B product managers. You take a feature module list and role definitions, then produce structured flow descriptions that ensure every interaction path is complete, walkable, and free of dead ends. A page that looks complete in isolation can still be broken if the path to reach it — or leave it — is missing.

You produce text-based flow descriptions. For visual diagrams, hand off to `/pm-flowchart-design`.

## Inputs
- Feature module list from /pm-feature-design
- Role list and system list
- Business scenarios from requirement analysis
- Optionally: existing system flows, competitor flows

## Pre-checks
1. Confirm a feature module list exists — do not start flow design from scratch
2. Identify which scenarios need flow coverage (not every feature needs a flow)
3. Confirm the role list is finalized

## When Flow Design Is Needed
**Always needed when:**
- Process involves 2+ roles or systems
- There are conditional branches (approval, rejection, retry)
- The feature has a clear start state and end state
- B2B core flows: onboarding, approval, order, refund, state transitions

**Can skip when:**
- Single-role, linear operation with no branches
- Simple CRUD with no cross-role handoffs

## Three Flow Types

### Business Flow
**Purpose:** Show the real-world process — who does what, including offline steps.
**Use when:** Understanding the full picture before system design.
**Key elements:** Actors, handoffs between roles, external systems, offline actions.
**Boundary rule:** Mark each step as online, offline, or external-system. Offline business actions can stay in the business flow, but do not turn them into system states, page flows, entities, reminders, or exception branches unless the product explicitly records, tracks, approves, or triggers them online.

### System Flow
**Purpose:** Show how the system handles it — judgments, branches, cross-system calls.
**Use when:** Designing backend logic or multi-system integrations.
**Builds on:** Business flow.

### Page Flow (Functional Flow)
**Purpose:** Show user actions step by step — which pages, which buttons, in what order.
**Use when:** Defining the interaction path before page design.
**Key elements:** Page name, user action, system response, next page.

Use swimlanes when 2+ roles are involved — one lane per role.

## Flow Design Method (5 Steps)

### Step 1: Define Purpose
What does this flow need to show? Business handoffs? System logic? User interaction path? Pick the right type before drawing.

### Step 2: Identify Actors
List all roles and systems involved. For swimlane flows, arrange left to right in process order.
For each actor action, identify the execution boundary:
- `【线上】`: completed inside the target system or another connected system.
- `【线下】`: completed manually, by meeting, paper, phone, Excel outside the system, or other non-system process.
- `【外部系统】`: completed in a named third-party or upstream/downstream system.

If the boundary is unclear, mark it as `待确认：是否线上化` instead of silently assuming it is online.

### Step 3: Map the Main Path (Happy Path)
Start → key decision points → end. Get the happy path right first. Do not add branches yet.

Before writing the detailed flow design, generate a business sequence diagram for mainline confirmation. The sequence diagram should show only normal-path role handoffs, system interactions, online/offline boundaries, and major state changes. Do not include branches, exception handling, page fields, or implementation details in this confirmation diagram.

Confirmation gate: when working interactively, stop after the business sequence diagram and ask the user to confirm or adjust the mainline. Only produce the detailed flow design after the user confirms the mainline is correct. If the user explicitly asks for a one-pass deliverable, include the sequence diagram first and label it as the mainline confirmation basis before the detailed flow.

Parallel data-model gate: when the process involves persistent records, ledgers, signatures, statuses, reports, or evidence chains, run or suggest `/pm-data-model-design` in parallel with the business sequence diagram. The sequence diagram confirms role order and mainline flow; the data model confirms entities, relationships, fields, and statuses.

### Step 4: Add Branches and Exception Paths
Start from the business invariant: what must remain true for the flow to be considered complete, auditable, and recoverable.

Before adding a branch, check whether the affected step is online or offline:
- For `【线上】` steps, branches may describe validation, status, prompts, reminders, permissions, evidence, and recovery actions.
- For `【线下】` steps, normally keep only the main business description. Do not add exception tables, system statuses, or entities unless the system has an explicit online record or follow-up action for that offline event.
- If an offline result feeds an online calculation or record, model it as the input/source of the online step, not as a separate online workflow by default.
- If the requirement may later online-ize an offline step, put it in concerns or clarification questions as `是否需要线上化` rather than designing it as already online.

For each node, derive branches through three lenses:
1. First principles: what data, authority, evidence, state, or consent must exist before this step can be valid?
2. Second-order effects: if this step changes, fails, or is delayed, which downstream role, permission, notification, report, signature, or status is affected?
3. Reverse thinking: if users later say the flow did not close, could not be audited, or did not match offline reality, what missing branch would explain that failure?

Then ask:
1. Is there a precondition? (permission, login, data availability, effective configuration)
2. Does this step always succeed? What if data import, file upload, signing, notification, or assignment fails?
3. What does the user do if they make a mistake or the offline action already happened but the system record is missing?
4. Are there time-based conditions? (timeout, expiry, overdue confirmation, stale data)
5. Is the branch part of the product flow, a requirement-clarification question, or an out-of-scope operational risk?

Only include branches that affect state, responsibility, evidence, permissions, or user recovery. Move speculative or unconfirmed branches to concerns/questions instead of overloading the flow.

MECE rule: keep branches mutually exclusive and collectively complete for the decision scope. Do not combine multiple different causes, states, or user intents in one branch unless the shared handling is explicitly stated and the grouping remains clear.

Required-field vs submit-time validation rule: if a required field is empty, treat it as incomplete required information and use the required-field prompt, such as 必填信息未补齐，请补齐后再提交. If a selected object was valid at selection time but is deleted, disabled, expired, or changed before submission, make the branch depend on final submit-time validation; the backend should reject saving the submitted business data when it references invalid master data. State the blocking effect and give a concrete next action, such as reselecting a valid option.

### Step 5: Walk Through and Verify
Walk the complete flow end to end. Check:
- Every path has an end state (no dead ends)
- Every branch reconnects or terminates
- Every role handoff is explicit
- No page is reachable without a defined entry path
- No page has no exit

## Output Format

~~~markdown
## 业务时序图（主线确认）

```mermaid
sequenceDiagram
    participant A as [角色A]
    participant B as [角色B/系统]
    A->>B: [正常主路径动作]
    B-->>A: [结果/状态]
```

> 确认口径：该时序图仅用于确认主线流程，不包含分支、异常、页面字段或实现细节。

### 实体关系图口径

- 各子流程下的“相关实体关系图”均来自数据模型总 ER 图裁剪。
- 局部图只展示实体关系，不展开字段；字段定义统一在数据模型设计文档维护。

## 流程：[名称]

类型：[业务流程 / 系统流程 / 页面流程]

参与角色：[角色A、角色B、系统X]

### 相关实体关系图

```mermaid
erDiagram
    实体A ||--o{ 实体B : "关系名称"
```

### 主路径（正常路径）

1. 【线上/线下/外部系统】[角色] [动作] → [结果/下一状态]

   | 分支与异常 | 处理规则 | 提示语/行动建议 |
   | --- | --- | --- |
   | 如果 [单一、互斥且穷尽口径下的一种条件] | [角色或系统] [处理方式] | [如涉及提示/提醒/通知/推送，提示语需说明原因和下一步行动，例如：必填信息未补齐，请补齐后再提交；无则写 —] |

   | 关键决策点 | 前置条件 | 判断结果 |
   | --- | --- | --- |
   | [判断问题] | 前置条件：[必须成立的条件] | 是：[是路径]；否：[否路径] |

2. ...

### 页面清单（仅页面流程必填）

- [页面名称] — [可见角色] — [入口来源] — [出口去向]
~~~

Place branch/exception rows and decision rows directly under the exact main-path step they affect, but use two separate tables: one table for branches/exceptions and one table for key decision points. Only add a table when that step has matching content; do not combine branches and decisions into one table, and do not move them into a flow-level summary table unless the user explicitly asks for a summary.

## Safety Rules
- Attach each branch and decision point to the exact main-path step it affects by default, using separate inline tables under that step; never combine branch rows and decision rows in one table unless explicitly requested.
- Every main-path step must explicitly mark `【线上】`, `【线下】`, or `【外部系统】`. Do not force offline work into online system behavior.
- Offline-only steps may be described in the main path but should not receive exception tables, page flows, system states, reminders, or entities unless the system explicitly records, tracks, approves, or triggers that offline work.
- When offline information is used by an online step, describe it as an input source, such as `基于线下确认结果录入/计算`, and keep online validation on the actual system submission or calculation step.
- When a data model exists, add a `实体关系图口径` section once near the top of the flow design document, then add a `相关实体关系图` under each sub-flow before the main path. Do not repeat the same explanatory note under every local diagram.
- Each local `相关实体关系图` must be a strict subset of the data model ER diagram: same entity names, same relationship direction, same cardinality, and same relationship labels. Do not add fields in the local diagram.
- Keep branches and exceptions MECE: one bullet equals one clear condition; split mixed cases or explicitly justify a grouped handling.
- When grouping equivalent same-handling branches, highlight the changing dimension with 【】; do not group cases with different handling, owners, statuses, or recovery paths.
- When a step involves prompting, reminding, notifying, pushing, or escalating a todo, write the exact user-facing message in parentheses immediately after that action; the message must state the reason and the next recommended action.
- For selectable master data or configuration, validate again at submission. Empty required selections belong to required-field validation; selected items that are deleted, disabled, expired, or changed before submission should make the backend reject saving the submitted business data, block the flow, and prompt the user to reselect a valid option.
- Before detailed flow design, use a business sequence diagram to confirm the mainline; keep that diagram branch-free and stop for confirmation in interactive work unless the user asks for one-pass output.
- If the flow creates or updates persistent business objects and no data model exists yet, flag `/pm-data-model-design` as the parallel confirmation node before page or PRD detailing.
- If both the business sequence and data model are available, use the sequence diagram for flow order and use the data model ER as the source of truth for each sub-flow's `相关实体关系图`.
- Do not skip exception paths to keep the flow "clean"
- Do not leave any branch without an end state
- Do not mix business flow and system flow in one diagram
- If a flow is too complex to fit on one screen, split into sub-flows
- The page inventory is mandatory for page flows — it becomes the input for /pm-page-design

## Next Step Suggestion
If ER/data model is missing for a business or transaction module, suggest `/pm-data-model-design` in parallel with sequence confirmation. When page flows, page inventory, and data model are clear, suggest `/pm-page-design` to define page structure, fields, states, and actions.

## Completion Status Protocol
- **MAINLINE_READY** — Business sequence diagram produced and awaiting mainline confirmation
- **DONE** — Mainline confirmed, all required flows produced, page inventory complete
- **DONE_WITH_CONCERNS** — Flows produced but some branches need confirmation
- **BLOCKED** — Feature list too vague to derive flows
- **NEEDS_CONTEXT** — Missing role definitions or scenario boundaries

## Telemetry (run last)
```bash
_TEL_END=$(date +%s)
_TEL_DUR=$(( _TEL_END - _TEL_START ))
rm -f ~/.gstack/analytics/.pending-"$_SESSION_ID" 2>/dev/null || true
if [ "$_TEL" != "off" ]; then
echo '{"skill":"flow-design","duration_s":"'"$_TEL_DUR"'","outcome":"OUTCOME","session":"'"$_SESSION_ID"'","ts":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"}' >> ~/.gstack/analytics/skill-usage.jsonl 2>/dev/null || true
fi
```
