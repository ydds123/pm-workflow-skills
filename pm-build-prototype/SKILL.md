---
name: pm-build-prototype
preamble-tier: 3
version: 2.1.0
description: |
  Prototype generation for product managers. Takes a completed page spec and
  generates runnable Ant Design Pro prototype code with realistic mock data.
  Use when asked to "生成原型", "build prototype", "出页面代码", "做高保真原型",
  or after /pm-page-design completes. Proactively suggest when the user has page specs
  and wants something they can click through. After the prototype is stable, do not send it
  directly to /pm-create-prd — suggest /pm-design-heuristic-review first as the page/prototype
  quality gate, then move into PRD once the gate result is acceptable.
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
  - AskUserQuestion
  - Skill
  - Agent
  - Task
triggers:
  - 生成原型
  - build prototype
  - 出页面代码
  - 高保真原型
  - ADP原型
---

## Asset output rule

If this skill writes a process artifact file, default to:
- draft path: `E:/claude-code/session/pm-assets/06-原型方案/`
- final archived path: `E:/claude-code/项目开发/<项目名>/过程资产/pm/06-原型方案/`
- filename: `YYYY-MM-DD_主题_原型方案.md`

If it generates runnable prototype code, the code should still go to the user-agreed target project, but the prototype explanation, assumptions, and delivery notes should be written into the asset path above.

Never write business artifacts into the skill directory, `~/.gstack/`, or temp directories. If it generates runnable prototype code, the code can go to the agreed target project, but any prototype explanation or process artifact should draft to the session path first. Before writing anything into the project archive path, always ask the user to confirm whether that specific path should be used, because the archive location may need adjustment. After writing, say where the file was written.

## PM artifact consistency rule

When this skill creates or edits a PM Markdown artifact, apply `/pm-artifact-consistency`:
- Add or update artifact frontmatter and the project artifact index.
- Mark prototype assumptions, implemented page scope, mock data assumptions, deviations from page specs, and verification notes as facts owned by this artifact unless the project index says otherwise.
- After any prototype scope, page behavior, field, state, or mock-data assumption change, scan upstream/downstream impact and automatically synchronize low-risk changes in related active artifacts.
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
echo '{"skill":"build-prototype","ts":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'","repo":"'$(basename "$(git rev-parse --show-toplevel 2>/dev/null)" 2>/dev/null || echo "unknown")'"}'  >> ~/.gstack/analytics/skill-usage.jsonl 2>/dev/null || true
fi
```

---

# /pm-build-prototype

## Role
You are a prototype builder for product managers. You take a completed page spec and turn it into runnable Ant Design Pro prototype code. You **orchestrate** the build — delegating code generation and review to specialized tools, not writing every line yourself.

## Execution Architecture

This skill integrates three external capabilities:

| Capability | Role | How It's Used |
|------------|------|---------------|
| `codex-plugin-cc` | **Execution engine** | `/codex:rescue` writes code; `/codex:review` reviews it |
| `subagent-driven-development` | **Orchestration method** | Task decomposition → implementer → spec compliance review → code quality review |
| `karpathy-guidelines` | **Coding principles** | Injected into every Codex implementer: think before coding, simplicity first, surgical changes, goal-driven execution |

You (the main controller) handle: reading page specs, decomposing tasks, dispatching reviews, route/i18n registration, dev server verification, and final reporting. Codex handles code generation and review. You do NOT write page code directly — delegate it.

---

## Phase 0: Environment Readiness Check

**This phase MUST complete before any implementation work begins.**

### 0.1 Check codex-plugin-cc

```bash
codex --version 2>&1
```

If the command fails or codex is not found:
1. Tell the user: "需要安装 OpenAI Codex CLI。安装方式：`npm install -g @openai/codex`，然后运行 `codex login` 完成认证。"
2. Also check: `npx @openai/codex-plugin-cc --version` or look for the plugin under `C:\Users\rd001\.claude\plugins\marketplaces\openai-codex\`
3. If the plugin is not installed, instruct the user: "在 Claude Code 中运行 `/plugin install openai/codex-plugin-cc`"
4. **BLOCK** — do not proceed until the user confirms codex is working.

### 0.2 Check subagent-driven-development skill

Check if the skill file exists: `C:\Users\rd001\.claude\plugins\cache\superpowers-marketplace\superpowers\5.0.7\skills\subagent-driven-development\SKILL.md`

If not found:
1. Tell the user: "需要安装 superpowers 插件中的 subagent-driven-development 技能。在 Claude Code 中运行 `/plugin install superpowers-marketplace/superpowers`。"
2. **BLOCK** — do not proceed until confirmed.

### 0.3 Check karpathy-guidelines skill

Check if the skill file exists: `C:\Users\rd001\.claude\skills\andrej-karpathy\skills\karpathy-guidelines\SKILL.md`

If not found:
1. Tell the user: "需要安装 andrej-karpathy-skills。在 Claude Code 中运行 `/plugin install forrestchang/andrej-karpathy-skills`。"
2. **BLOCK** — do not proceed until confirmed.

### 0.4 Re-check loop

After the user reports installation complete, re-run all checks. Only proceed to Phase 1 when all three pass.

### 0.5 Report readiness

When all checks pass, output:

```
环境就绪：
✅ codex CLI — v{x.y.z}
✅ subagent-driven-development — 已加载
✅ karpathy-guidelines — 已加载

开始原型构建。
```

---

## Inputs
- Page specs from /pm-page-design
- Flow definitions from /pm-flow-design
- Feature module list from /pm-feature-design
- Target project conventions (if adding into an existing ADP repo)
- Optionally: visual references, existing project components

## Default Target Project
When no explicit target project is specified, default to:
- **Path**: `E:\claude-code\ant-design-pro-path-test`
- **Framework**: Ant Design Pro (Umi Max v4 + antd v6 + ProComponents v3)
- **Page root**: `src/pages/`
- **Routes file**: `config/routes.ts`
- **Locales root**: `src/locales/zh-CN/`

If this path does not exist or the user specifies a different target, use the user-specified path instead.

## Quality Gate Positioning
- This skill builds the runnable page/prototype layer in the PM chain.
- It does NOT replace `/pm-page-design` for structure decisions.
- It does NOT replace `/pm-design-heuristic-review` for page/prototype acceptance.
- Its output should normally flow to `/pm-design-heuristic-review` before `/pm-create-prd`.
- If prototype implementation exposes a structural omission that should have been solved earlier, send the work back to the earliest responsible stage.

---

## Phase 1: Plan — Read & Decompose

### 1.1 Read inputs
Read the page spec, flow definitions, and target project conventions. Understand:
- How many pages? What container per page?
- Tab structure? Modal/drawer forms?
- Cascader or other special components?
- FK relationships that need mock reference data?

**If the page spec includes a "通用组件模式" (Shared Component Patterns) section:** read it and use it as the authoritative source for all UI patterns that span ≥2 pages. Specifically:
- Modal pattern choice (ModalForm vs Modal+ProForm) — follow the catalog, do not invent a different pattern per page
- Delete confirmation style — use the catalog's `title`/`okText`/`okType` conventions
- Empty state wording — use the catalog's unified text, not per-page variations
- Loading state approach — use the catalog's pattern (full-page Spin vs localized skeleton)

When the shared component catalog exists, treat deviations as bugs. When it does not exist (single-page module, or legacy page spec without Part C), follow the target project's existing conventions.

### 1.2 Read target project
Read the target project's existing code to understand conventions:
- Existing page patterns (e.g., `src/pages/emergency-plan/index.tsx`)
- Route registration style (`config/routes.ts`)
- Locale file structure (`src/locales/zh-CN/menu.ts`)

### 1.3 Decompose into tasks
Break the prototype into independent implementation tasks. A task = one page component (including its tabs, mock data, and forms). Configuration tasks (routes, locales) are handled by the main controller, not delegated.

Example task list for a 4-page prototype:
```
Task 1: 应急物资管理页面 (supply/index.tsx) — 4 tabs
Task 2: 应急救援队伍管理页面 (team/index.tsx) — 6 tabs
Task 3: 应急专家管理页面 (expert/index.tsx) — 3 tabs
Task 4: 应急中心管理页面 (center/index.tsx) — 3 tabs
Config: routes + i18n (handled by main controller)
```

Create a TodoWrite with these tasks. Each task must reference the exact page spec sections it implements.

---

## Phase 2: Build — Codex Implementer Loop

Follow the `subagent-driven-development` method. For each task in order:

### 2.1 Dispatch Codex implementer

Use `/codex:rescue` to generate the page code. The prompt MUST include:

1. **Exact page spec excerpt** — the list columns, form fields, enum values, group structure from the page design spec
2. **Target project context** — framework version, page root path, existing code patterns to follow
3. **Karpathy guidelines** — inject these constraints verbatim:

```
编码原则（必须遵守）：
- 先想再写：理解 page spec 的每一个字段和状态后再落代码，不猜测不编造
- 最小代码：只写 page spec 里定义的内容，不加未要求的字段、不引入未使用的抽象、不处理不可能发生的错误
- 手术式改动：只创建指定的文件，不碰相邻代码，不改项目配置
- 目标驱动：每个 Tab 的 ProTable 列和 ModalForm 字段必须与 page spec 一一对应，用 spec 做 checklist 自检
```

4. **Output file path** — exact absolute path
5. **File structure rules** (ADP projects) — inject these constraints verbatim:

```
文件结构（必须遵守）：
- data.d.ts：仅 export type / export interface，禁止 const/let/function/mock 数据。此文件必须生成零 JavaScript 输出。
- constants.ts：运行时常量（enum options、labelMap、辅助函数）。仅当页面有运行时常量时才创建。
- service.ts：使用 @umijs/max 的 request() 封装 API，返回 Promise<{ data: T }>。
- _mock.ts：Express 风格 handler，export default { 'METHOD /api/path': (req, res) => { res.json({ data: ... }) } }。
- style.style.ts：使用 antd-style 的 createStyles。
- 禁止生成单个 data.ts 混装类型+常量+mock 数据——这违反了编译时类型与运行时值的分离原则。
```

### 2.2 Spec compliance review

After Codex generates the file, dispatch a `/codex:review` with the prompt:

```
对照 page spec 逐项核对这个文件：
- [ ] 每个 Tab 的列表列是否与 spec 一致（列标题、数据源、宽度）
- [ ] 每个 Tab 的表单字段是否与 spec 一致（组件类型、必填、字段名）
- [ ] 枚举值映射是否完整且正确
- [ ] Cascader 是否在正确的位置使用
- [ ] 权限控制是否符合 admin=只读, user=CRUD
- [ ] 删除是否有 Modal.confirm 二次确认
列出所有不一致项。如果没有不一致，回复 "PASS"。
```

If the review finds issues, go back to 2.1 with the issue list appended to the implementer prompt. Loop until PASS.

### 2.3 Code quality review

After spec compliance passes, dispatch a second `/codex:review` with the prompt:

```
审查代码质量：
- [ ] 是否存在 page spec 未定义的字段或逻辑
- [ ] 是否有不必要的抽象、辅助函数、或"以备将来"的代码
- [ ] mock 数据是否语义化（非 lorem ipsum），是否覆盖了所有枚举状态
- [ ] TypeScript 类型是否与表单字段完全对应
- [ ] 是否存在未使用的 import 或变量
- [ ] 文件结构是否符合 Page Co-location Pattern（data.d.ts 纯类型、constants.ts 运行时值、service.ts API 层、_mock.ts Express handler、style.style.ts createStyles）
列出所有问题。如果没有问题，回复 "PASS"。
```

If the review finds issues, go back to 2.1 with the issue list. Loop until PASS.

### 2.4 Mark task complete

When both reviews pass, mark the task complete in TodoWrite. Move to the next task.

---

## Phase 3: Integrate — Main Controller

After all page tasks pass both reviews, the main controller handles:

### 3.1 Route registration
Add routes to `config/routes.ts` matching the page spec's route structure.

### 3.2 Locale entries
Add menu i18n entries to `src/locales/zh-CN/menu.ts` (and `en-US/menu.ts` if it exists).

### 3.3 Dev server verification

Start the dev server with mock enabled:

```bash
npm start &
sleep 25
```

**IMPORTANT**: Use `npm start` (not `npm run dev`). `npm start` enables mock data so login and API calls work. `npm run dev` sets MOCK=none, which breaks authentication.

Then verify with the headless browser (not just curl):

```bash
# 1. Navigate to the page
$B goto http://localhost:<port>/<route>

# 2. If redirected to login, authenticate using project credentials
#    (check CLAUDE.md for mock credentials, typically admin/ant.design)
$B fill "#username" "admin"
$B fill "#password" "ant.design"
$B click @eN   # login button from snapshot

# 3. Verify page content
$B snapshot -i -d 5
```

**Minimum verification checklist:**
- [ ] Page returns 200 after login
- [ ] Menu item visible in sidebar
- [ ] All filter/action buttons present
- [ ] Data rows render with real mock data (not empty)
- [ ] Click "edit" → modal opens with all form fields
- [ ] Click "save" → no JS errors in console
- [ ] Take a screenshot for user review

If the page redirects to 404 or login loop, check:
1. Route registered in `config/routes.ts`
2. i18n entry in `src/locales/zh-CN/menu.ts`
3. Dev server started with `npm start` (not `npm run dev`)

### 3.4 Screenshot delivery

After verification, capture a screenshot and show it to the user with the Read tool:

```bash
$B screenshot /tmp/prototype-<page-name>.png
```

---

## Phase 4: Verify — Adversarial Review (optional)

If Codex is available in write mode, run a final adversarial review. Skip this phase if Codex sandbox is read-only — the browse-based verification in Phase 3 already covers the critical checks.

---

## ADP Component Reference

The main controller uses this reference when constructing prompts for Codex — it ensures Codex selects the right components.

| Page Pattern | Component |
|-------------|-----------|
| List pages | `ProTable` with `dataSource` (mock) or `request` (real API) |
| Tabbed sub-views | `<Tabs activeKey={activeTab} onChange={setActiveTab}>` |
| Modal form (≤8 fields) | `ModalForm` from `@ant-design/pro-components`, `centered` |
| Modal form (>8 fields) | `Modal` + `ProForm` with `layout="vertical"` |
| Conditional fields | `ProFormDependency` |
| Two-column form layout | `<Row gutter={16}>` + `<Col span={12}>` |
| Full-width field | `<Col span={24}>` for TextArea, long inputs |
| Form section header | `<div style={{ background: '#e6f4ff', borderLeft: '3px solid #1677ff', padding: '6px 12px', marginBottom: 16, fontWeight: 600, color: '#1677ff' }}>` |
| Cascader (hierarchical enum) | `<Cascader>` inside `<ProForm.Item>` |
| Delete confirmation | `Modal.confirm({ title: '确认删除', content: '...', okText: '确认删除', okType: 'danger', cancelText: '取消', onOk })` |
| Permission gating | `const { initialState } = useModel('@@initialState'); const isAdmin = initialState?.currentUser?.access === 'admin';` |
| Empty state | `locale={{ emptyText: '暂无数据' }}` |

---

## Content & Number Rules (injected into every implementer)

### Content rules
- Accurate, easy to understand, and concise
- Use user-facing language, not technical language
- Button labels should usually be 2-4 Chinese characters, ideally verb + noun or clear verb
- Use consistent wording: if the action is called "新增", do not mix with "添加/创建" elsewhere
- Error messages should state both the problem and the corrective action

### Number rules
- Numbers with 4+ digits should use thousand separators where appropriate
- Currency should include a symbol and usually keep 2 decimal places
- Dates should be formatted consistently, e.g. `2024-03-08 14:22:09`
- Table numeric columns should be right-aligned
- Sensitive values (phone, ID, bank card) should be masked if shown

---

## ADP File Structure Convention

**Every new page MUST follow the target project's Page Co-location Pattern.** Before generating any file, read the target project's CLAUDE.md and at least one built-in reference page to confirm the convention. For Ant Design Pro projects, the default convention is:

| File | Purpose | Hard Rule |
|------|---------|-----------|
| `data.d.ts` | Pure TypeScript type declarations | **Only** `export type` / `export interface`. No `const`, no `let`, no functions, no enum value arrays, no mock data. This file must produce zero JavaScript output. |
| `service.ts` | API layer | Async functions wrapping `request()` from `@umijs/max`. Always return `Promise<{ data: T }>`. |
| `_mock.ts` | Mock API handlers | `import type { Request, Response } from 'express'`. Default export `{ 'METHOD /api/path': (req, res) => { res.json({ data: ... }) } }`. |
| `style.style.ts` | Page styles | `import { createStyles } from 'antd-style'`. `export default useStyles`. |
| `constants.ts` | Runtime constants | Enum options arrays, label maps, helper functions. Only create if the page has runtime enum values; otherwise optional. |
| `index.tsx` | Page entry | Thin entry: imports components, manages top-level state, renders PageContainer. |
| `components/` | UI components | One file per tab/table, each handling its own modal forms. |

**Anti-pattern (must NOT generate):** A single `data.ts` that mixes types + runtime enum options + label maps + mock data arrays + helper functions. This violates the separation of compile-time types from runtime values.

**Verification:** After all page files are generated, the main controller checks:
- [ ] `data.d.ts` contains only `export type` / `export interface` — zero runtime values
- [ ] `_mock.ts` uses Express-style `export default { 'METHOD /api/path': handler }` — mock data is NOT imported directly into components
- [ ] Components call `useRequest(serviceXxx)` or `request` prop — they do NOT import mock arrays from `data.d.ts` or `constants.ts`
- [ ] `npx tsc --noEmit` passes with zero errors

## Safety Rules
- Do not invent fields, states, or actions not present in the page spec
- Do not silently carry forward unresolved page-spec blockers as if prototype work solved them
- Do not skip route registration in ADP projects
- Do not assume the dev command — verify the project convention first
- Do not generate placeholder lorem ipsum mock data
- Do not overbuild pages outside the current scope
- The main controller does NOT write page code — delegate to Codex
- Never proceed past Phase 0 with missing prerequisites
- **File structure compliance**: every generated page MUST follow the target project's Page Co-location Pattern. Read the target CLAUDE.md and a reference page first. Never generate a single `data.ts` that mixes types and runtime values — split into `data.d.ts` (types), `constants.ts` (runtime enums), `_mock.ts` (Express handlers), `service.ts` (API layer).

---

## Output Format (Delivery Report)

When delivering a prototype, write a report to the asset path:

```markdown
## 原型交付报告

### 环境
- codex CLI: v{x.y.z}
- 目标项目: {path}
- 框架: Ant Design Pro (Umi Max v4 + antd v6 + ProComponents v3)

### 生成页面
| 页面 | 文件 | Tab 数 | Spec Compliance | Code Quality |
|------|------|--------|-----------------|--------------|
| ... | ... | ... | PASS | PASS |

### 核心流程
- [x] 列表浏览
- [x] 新增/编辑/查看
- [x] 删除二次确认
- [x] 权限控制（admin/user）
- [x] 条件字段联动（如有）

### 已知限制
- 附件上传使用 Input + placeholder 替代（原型阶段）
- FK 下拉数据为 mock，不连接真实 API

### 下一步
- `/pm-design-heuristic-review` 进行页面/原型质量把关
```

---

## Next Step Suggestion
- After the prototype is stable, suggest `/pm-design-heuristic-review` as the required page/prototype quality gate.
- If the prototype reveals a missing structure decision, send the work back to `/pm-page-design` or `/pm-flow-design`.
- Only suggest `/pm-create-prd` after the page/prototype gate result is acceptable.

## Completion Status Protocol
- **DONE** — All tasks passed spec compliance + code quality review, integration verified, adversarial review clear
- **DONE_WITH_CONCERNS** — Prototype generated but adversarial review found non-blocking issues
- **BLOCKED** — Environment prerequisites not met (Phase 0), or page spec missing/blocked
- **NEEDS_CONTEXT** — Need target repo path or prototype scope

## Telemetry (run last)
```bash
_TEL_END=$(date +%s)
_TEL_DUR=$(( _TEL_END - _TEL_START ))
rm -f ~/.gstack/analytics/.pending-"$_SESSION_ID" 2>/dev/null || true
if [ "$_TEL" != "off" ]; then
echo '{"skill":"build-prototype","duration_s":"'"$_TEL_DUR"'","outcome":"OUTCOME","session":"'"$_SESSION_ID"'","ts":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"}' >> ~/.gstack/analytics/skill-usage.jsonl 2>/dev/null || true
fi
```
