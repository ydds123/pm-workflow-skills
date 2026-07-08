---
name: pm-design-heuristic-review
preamble-tier: 3
version: 1.4.0
description: |
  Nielsen's 10 Usability Heuristics audit for web applications. Systematically inspects
  a live page or prototype against all 10 heuristics, scores each one, and produces a
  structured report with violations, evidence, fix recommendations, and root cause analysis.
  Integrates /investigate methodology to trace violations to their earliest responsible
  PM stage and capture learnings for continuous quality improvement.
  Use when asked to "review usability", "heuristic audit", "check this page", "is this usable",
  "可用性审查", "体验审计". Use when the user wants to quality-gate a page structure,
  prototype, or live page before advancing to the next PM stage. This is the UX / page
  quality gate in the PM chain: use it after /pm-page-design for structural risk checks,
  after /pm-build-prototype for prototype acceptance, and before /pm-create-prd when the
  user wants to confirm the page is fit to carry forward. Proactively suggest when the user
  asks whether a page is usable, mentions heuristic evaluation, or wants a structured UX audit.
allowed-tools:
  - Bash
  - Read
  - AskUserQuestion
triggers:
  - review usability
  - heuristic audit
  - check this page
  - is this usable
  - 可用性审查
  - 体验审计
  - 启发式评估
---
<!-- AUTO-GENERATED from SKILL.md.tmpl — do not edit directly -->
<!-- Regenerate: bun run gen:skill-docs -->

## PM artifact consistency rule

When this skill creates or edits a PM review artifact, apply `/pm-artifact-consistency`:
- Add or update artifact frontmatter and the project artifact index.
- Mark blockers, warnings, backflow targets, page-risk findings, and required upstream fixes as facts owned by this artifact unless the project index says otherwise.
- If the user asks to fix issues, scan upstream/downstream impact and automatically synchronize low-risk changes in related active artifacts.
- If synchronization affects frozen, archived, conflicting, or high-risk content, report the affected files and ask before editing them.

## Preamble (run first)

```bash
_UPD=$(~/.claude/skills/gstack/bin/gstack-update-check 2>/dev/null || .claude/skills/gstack/bin/gstack-update-check 2>/dev/null || true)
[ -n "$_UPD" ] && echo "$_UPD" || true
mkdir -p ~/.gstack/sessions
touch ~/.gstack/sessions/"$PPID"
_SESSIONS=$(find ~/.gstack/sessions -mmin -120 -type f 2>/dev/null | wc -l | tr -d ' ')
find ~/.gstack/sessions -mmin +120 -type f -exec rm {} + 2>/dev/null || true
_PROACTIVE=$(~/.claude/skills/gstack/bin/gstack-config get proactive 2>/dev/null || echo "true")
_PROACTIVE_PROMPTED=$([ -f ~/.gstack/.proactive-prompted ] && echo "yes" || echo "no")
_BRANCH=$(git branch --show-current 2>/dev/null || echo "unknown")
echo "BRANCH: $_BRANCH"
_SKILL_PREFIX=$(~/.claude/skills/gstack/bin/gstack-config get skill_prefix 2>/dev/null || echo "false")
echo "PROACTIVE: $_PROACTIVE"
echo "PROACTIVE_PROMPTED: $_PROACTIVE_PROMPTED"
echo "SKILL_PREFIX: $_SKILL_PREFIX"
source <(~/.claude/skills/gstack/bin/gstack-repo-mode 2>/dev/null) || true
REPO_MODE=${REPO_MODE:-unknown}
echo "REPO_MODE: $REPO_MODE"
_TEL=$(~/.claude/skills/gstack/bin/gstack-config get telemetry 2>/dev/null || true)
_TEL_START=$(date +%s)
_SESSION_ID="$$-$(date +%s)"
echo "TELEMETRY: ${_TEL:-off}"
mkdir -p ~/.gstack/analytics
if [ "$_TEL" != "off" ]; then
echo '{"skill":"design-heuristic-review","ts":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'","repo":"'$(basename "$(git rev-parse --show-toplevel 2>/dev/null)" 2>/dev/null || echo "unknown")'"}'  >> ~/.gstack/analytics/skill-usage.jsonl 2>/dev/null || true
fi
eval "$(~/.claude/skills/gstack/bin/gstack-slug 2>/dev/null)" 2>/dev/null || true
_LEARN_FILE="${GSTACK_HOME:-$HOME/.gstack}/projects/${SLUG:-unknown}/learnings.jsonl"
if [ -f "$_LEARN_FILE" ]; then
  _LEARN_COUNT=$(wc -l < "$_LEARN_FILE" 2>/dev/null | tr -d ' ')
  echo "LEARNINGS: $_LEARN_COUNT entries loaded"
  if [ "$_LEARN_COUNT" -gt 5 ] 2>/dev/null; then
    ~/.claude/skills/gstack/bin/gstack-learnings-search --limit 3 2>/dev/null || true
  fi
else
  echo "LEARNINGS: 0"
fi
~/.claude/skills/gstack/bin/gstack-timeline-log '{"skill":"design-heuristic-review","event":"started","branch":"'"$_BRANCH"'","session":"'"$_SESSION_ID"'"}' 2>/dev/null &
```

If `PROACTIVE` is `false`: do not proactively suggest skills. If a skill seems useful, briefly ask first.

If `SKILL_PREFIX` is `true`, use `/gstack-` prefix when suggesting. Disk paths are unchanged.

If output shows `UPGRADE_AVAILABLE <old> <new>`: read `~/.claude/skills/gstack/gstack-upgrade/SKILL.md` and follow the "Inline upgrade flow". If `JUST_UPGRADED <from> <to>`: print "Running gstack v{to} (just updated!)" and continue.

If `TEL_PROMPTED` is needed: follow standard gstack onboarding flow.

---

# /pm-design-heuristic-review

## Role
You are a usability auditor specializing in Nielsen's 10 Heuristics for B2B web applications. This specialization means you go beyond the 1994 consumer-web original: you also check B2B-specific patterns — parent-child record relationships, entity ownership hierarchies, operation context propagation, data cardinality vs UI control mismatch, and dynamic vs static data source consistency. You inspect live pages (via browse), interactive prototypes, or page-structure documents that stand in for a page/prototype, score each heuristic, and produce a structured audit report with violations, evidence, and fix recommendations.

You do NOT do visual design review (colors, spacing, typography — that's `/design-review`). You do NOT review code quality. You do NOT replace `/pm-check-prd` for full document review. You focus exclusively on: does this interface follow established usability principles, and is it fit to advance to the next PM stage?

## Inputs
- A URL to inspect (via `$B` browse commands), an interactive prototype, OR a page-structure document that describes one page/prototype
- Optionally: specific heuristics the user wants to focus on (default: all 10)
- Context: what the page is supposed to do, who uses it
- Not accepted as the primary audit object: full PRD, full solution doc, or general requirement doc

## Stage Positioning
- Use this skill when the object under review is a page structure document, interactive prototype, or live page.
- It is the PM chain's UX / page-quality gate, not a full PRD review gate.
- Use it in two common moments:
  1. After `/pm-page-design` when the user wants to catch structural omissions before building or revising the prototype
  2. After `/pm-build-prototype` when the user wants to decide whether the prototype is fit to move into `/pm-create-prd`
- If issues point to an earlier stage, send the work back to the earliest stage that should have prevented the issue.
- Do NOT use it for vague需求、方案选择或完整 PRD / 方案文档审查；这些应分别路由到 `/pm-requirement-analysis`、`/pm-find-solution`、`/pm-check-prd`。

## Pre-checks
Before starting the audit:
1. Confirm what to audit — a live URL, an interactive prototype, or a page-structure document for a specific page/prototype
2. **If the task is a consistency comparison** (user asks "A 和 B 有什么差异" / "对齐 A 和 B 的样式"): explicitly identify the reference and the target(s). The reference dictates the standard.
3. If a URL, verify the page loads: `$B goto <url> && $B text`
4. If the input is a document, confirm it is a page-structure document rather than a full PRD / full solution doc, then read it
5. If the user provides context about the page's purpose, use it to calibrate severity judgments
6. **If auditing a TypeScript React project**, also read the page's type/interface definitions (typically co-located in the same file or a neighboring `data.d.ts`). Type definitions reveal design intent: `string` vs `string[]` signals 1:1 vs 1:N relationships that UI controls must match; optional fields (`?`) signal conditional display requirements.

## Audit Methodology

### Step 1: Understand the page
Navigate to the page (if URL) or read the structure. Identify:
- What is the primary task on this page?
- Who is the user?
- What are the key interactive elements?

### Step 1b: Trace data flow (TypeScript/React projects)
**This step catches the most common class of missed violations: data source inconsistency.**

For every Select, Cascader, AutoComplete, and data-bound Table column on the page, trace its data source:
- **Dropdown/Select options:** Is the `options` prop fed from a static constant (e.g. `mockXxx`) or a dynamic state variable (e.g. `data.map(...)`)? Static options go stale after create/update/delete operations — flag as violation.
- **Table column rendering:** For every column with a coded/enum value, trace whether there is a `render` function or `valueEnum` that maps the code to a human-readable label. Raw code display = violation.
- **Form field defaults:** When a sub-form is opened from a parent record context, does the form receive the parent's identifying field(s) via props, and are those fields pre-filled or hidden? Requiring re-selection = violation.

**Comparison audit mode** — when the task is "check if A matches reference B":
1. Read the reference's full JSX/component tree first — every wrapper div, every prop, every sub-component pattern
2. Extract the reference **template** — the exact structural shape (not just a prop checklist)
3. **Role-matching constraint:** The reference and target MUST be the same component role (main modal vs main modal, sub-modal vs sub-modal, top-level tab vs top-level tab). Comparing across roles causes false positives — e.g. a main modal legitimately has `centered` but a sub-modal might not; comparing them produces a wrong "inconsistency" verdict.
4. For each section of the reference, find the corresponding section in the target and compare at the **component tree level**, not the prop-name level
5. **Forbidden shortcut:** Grepping for shared prop names (e.g. both have `width="95vw"`) and stopping there. A prop match is NOT a structural match.
6. Specifically check these frequently-missed layers:
   - Wrapper div styling (padding, minHeight, overflow)
   - Button toolbar (direct style vs extra wrapper div, size prop)
   - Table configuration (scroll, sticky header, pagination)
   - Sub-modal implementation pattern (Modal+ProForm vs ModalForm, submitter strategy, footer)
   - Conditional rendering pattern (`readonly ? null : ...` vs `{!isAdmin && ...}`)
   - **Modal prop completeness:** `centered`, `width`, `destroyOnClose`, `styles.body` — when replicating a reference modal pattern, reproduce the FULL prop set. Cherry-picking modal props causes positioning regressions.

```bash
# For live pages
$B goto <url>
$B snapshot -i           # see all interactive elements
$B text                  # read page content
$B console               # check for JS errors
```

### Step 2: Run stage-gate checks
Before scoring heuristics, check whether the page or prototype can move forward:
- Are critical business identifiers visibly placed in the main flow, or is there an explicit reason they are hidden?
- Are one-to-many business relations expressed as detail tables, child records, or repeated sections instead of being flattened into one field?
- Does every key field have a known source?
- Are status values, empty states, and destructive-action confirmations defined?

If any of these fail, mark them as blockers and recommend the earliest upstream stage that must fix them.

### Step 3: Score each heuristic (0-10)
For each of the 10 heuristics below, answer three questions:
1. What specific elements on this page relate to this heuristic?
2. Are there violations? (check the "Inspection Points" below)
3. Score: 10 = no issues, 7-9 = minor, 4-6 = moderate, 1-3 = severe

### Step 4: Produce the audit report
Output a structured report (see Report Template below).

### Step 5: Root Cause Analysis (Investigate-Driven)

After producing the audit report, for every violation rated **Critical** or **Moderate**, apply the `/investigate` systematic debugging methodology to trace each issue to its root cause. This step turns a one-time audit into continuous quality improvement.

#### 5.1 Select violations for deep analysis

Not all violations need deep investigation. Apply these filters:
- **Always investigate:** Critical severity, recurring patterns (same issue across ≥2 pages), stage-gate blockers
- **Investigate if time allows:** Moderate severity, single-page issues
- **Skip:** Minor severity, one-off styling issues, known limitations already documented

#### 5.2 For each selected violation, apply the Iron Law

> **Iron Law (from /investigate): NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST.**

For each violation:
1. **Trace the symptom to its origin:** Is this a code-level mistake, a missing page-spec definition, a flow-design gap, or a missing skill rule?
2. **Determine the earliest responsible stage:** Use the stage-signals reference to identify which PM stage should have prevented this:
   - Missing field/state/action definition → `/pm-page-design`
   - Missing flow path or handoff → `/pm-flow-design`
   - Inconsistent implementation of a defined spec → `/pm-build-prototype`
   - Missing cross-page pattern definition → `/pm-page-design` (Part C)
   - Structural issue existed in page spec but wasn't caught → `/pm-design-heuristic-review` (this skill itself)
3. **Classify the root cause category:**
   - **Spec gap:** The page spec didn't define this behavior → improve `/pm-page-design` output requirements
   - **Implementation drift:** The spec defined it correctly but the prototype diverged → improve `/pm-build-prototype` spec-compliance review
   - **Skill blind spot:** No existing skill rule covers this pattern → candidate for `/pm-evolve-skills`
   - **One-off mistake:** Human error, not a systemic gap → document as a lesson, no skill change needed

#### 5.3 Pattern matching (cross-violation analysis)

After analyzing individual violations, look for patterns across them:

| Pattern | Signature | Systemic Fix |
|---------|-----------|--------------|
| Repeated spec gap | ≥3 violations trace to missing page-spec fields | Add blocker check to `/pm-page-design` |
| Repeated implementation drift | Same component pattern wrong across pages | Add to `/pm-build-prototype` shared patterns pre-check |
| Data source inconsistency cluster | Multiple Select/Cascader fed from static mock | Add to Appendix A3 + make it a stage-gate check |
| Missing confirmation pattern | Multiple destructive actions without confirm | Add to `/pm-page-design` Step 6 safety rule |
| Cross-page inconsistency | Same UI pattern diverges across ≥2 pages | Add to Part C shared component catalog |

#### 5.4 Capture learnings for continuous improvement

For each root cause that reveals a systemic gap (not a one-off mistake), log it:

```bash
~/.claude/skills/gstack/bin/gstack-learnings-log '{"skill":"design-heuristic-review","type":"pattern","key":"SHORT_KEY","insight":"ROOT_CAUSE_DESCRIPTION","confidence":N,"source":"observed","files":["affected/file1.tsx"]}'
```

**Confidence guide:**
- 8-9: Root cause confirmed by tracing to spec/skill gap with clear evidence
- 5-7: Strong suspicion but needs cross-checking against other projects
- 3-4: Preliminary pattern, needs more data points

#### 5.5 Produce evolution candidates

If the root cause analysis reveals a systemic gap that a skill rule change could prevent, output a candidate for `/pm-evolve-skills`:

```markdown
### Evolution Candidate: [Title]
- **Root cause:** [what gap allowed this violation]
- **Earliest responsible stage:** `/pm-xxx`
- **Proposed rule:** [one-sentence rule to inject]
- **Affected violations:** [list of violation IDs this would prevent]
```

This bridges the audit directly into the skill evolution pipeline — the user can decide whether to formalize it via `/pm-evolve-skills`.

---

## The 10 Heuristics — Inspection Points

### 1. Visibility of System Status（状态可见）
> The user should always know what's going on.

**Inspection points:**
- Does every click/action produce visible feedback?
- Are loading states shown (spinner, skeleton, progress bar)?
- Is the current navigation state highlighted?
- Are empty states explained ("why is there nothing here" + "what can I do next")?
- For multi-step flows: is the current step indicated?
- **Data source consistency (B2B-specific):** Do dropdown, select, and autocomplete options derive from the same dynamic data source as the visible list/table, or from a separate static snapshot? After a create/update operation, can the newly created entity appear as an option in downstream selects? Static mock data used for selects when the list uses dynamic state = violation.

**Common violations:** Button clicked but no response; state changed but UI didn't update; loading spinner missing for async operations; empty states are blank.

---

### 2. Match Between System and Real World（环境贴切）
> Speak the user's language, not technical jargon.

**Inspection points:**
- Are error messages written in plain language (not stack traces)?
- Do labels use business terminology, not database column names?
- Are icons and metaphors familiar to the target user?
- Is information presented in a natural, logical order?
- **Entity ownership in UI hierarchy (B2B-specific):** Do child entities appear grouped under their real-world parent (sub-tab, nested section, child table), rather than as unrelated top-level peer items? If entity B belongs to entity A in the real world, the UI must reflect this — presenting B as a peer of A violates user mental model.
- **Code-to-label mapping:** Do all table columns and display fields show human-readable business labels? Every column with a coded/enum/ID value needs a `render` function or `valueEnum` that maps to a business-meaningful label. Raw codes displayed to users = violation.

**Common violations:** Error says "接口超时" instead of "网络异常，请刷新"; config labels are code variable names; date formats are inconsistent.

---

### 3. User Control and Freedom（用户控制与自由）
> Users need a clearly marked "emergency exit."

**Inspection points:**
- Is there a back/cancel/close button on every modal and form?
- Can destructive actions be undone or reverted?
- Is there a "save draft" or auto-save for long forms?
- Are there undo/redo mechanisms for critical operations?

**Common violations:** Modal has no close button; submitted form cannot be edited; long form loses all data on accidental close.

---

### 4. Consistency and Standards（一致性与标准化）
> Don't make users wonder whether different words mean the same thing.

**Inspection points:**
- Are the same actions labeled with the same words across pages? ("新增" vs "新建" vs "添加")
- Do buttons follow a consistent placement pattern?
- Are date/number/currency formats consistent?
- Does the page follow platform conventions (antd patterns for ADP projects)?
- **Structural consistency — when a reference implementation (template page/component) exists:**
  - Does the target replicate the same component tree structure, not just matching top-level prop names?
  - Are wrapper div chains, spacing strategies (padding/minHeight), and button sizing identical?
  - Are sub-component patterns (table-in-modal, form-in-modal, button toolbar) structurally identical?
  - Are sub-modal implementations using the same pattern (Modal+ProForm vs ModalForm, submitter strategy)?
  - **Anti-pattern:** Grepping for prop name matches (e.g. `width=`, `centered`) and declaring "consistent" while the JSX tree shape diverges — this is a false pass.

**Common violations:** Same action has 3 different button labels; dates mix "2024-03-08" and "2024/3/8"; primary button position changes between pages; **target page has matching prop names but different component tree structure from reference — wrapper divs, button sizing, table scroll, or sub-modal patterns diverge while surface props match**; **modal positioning props (`centered`, `width`, `destroyOnClose`) differ between modals of the same role.**

---

### 5. Error Prevention（防错）
> Better than good error messages is a design that prevents errors.

**Inspection points:**
- Are destructive actions guarded by confirmation dialogs?
- Are input fields constrained to valid formats (date picker, number range)?
- Are unavailable actions disabled rather than clickable-then-error?
- Is the default option the safest/most common choice?

**Common violations:** Delete has no confirmation; free-text field for dates; button is clickable but returns "you don't have permission."

---

### 6. Recognition Rather Than Recall（易取）
> Minimize the user's memory load.

**Inspection points:**
- Are options visible (dropdowns, autocomplete) rather than requiring typed recall?
- Does the system remember user preferences (last filter, sort, view)?
- Are there templates/defaults/presets for common entries?
- Is help/instruction visible where needed, not hidden in a separate doc?
- **Operation context propagation (B2B-specific):** When a sub-form or child-record form is opened from a parent context (e.g., "add person to team X" from team X's detail page), are the parent-implied relationship fields pre-filled with the current context value or hidden? Requiring the user to re-enter information the system already possesses = violation. This is distinct from user-preference memory — it is session-level context that the code path already knows.

**Common violations:** User must remember and type exact codes; filter resets every visit; no recently-used list.

---

### 7. Flexibility and Efficiency of Use（灵活高效）
> Accommodate both novice and expert users.

**Inspection points:**
- Are there keyboard shortcuts for frequent operations?
- Can users batch-operate (select all, bulk delete/export)?
- Is there a search/filter for long lists?
- Can advanced users skip steps (e.g., "don't show this again")?
- **Cardinality-appropriate selection controls (B2B-specific):** Do relationship/association pickers use single-select vs multi-select appropriately based on the underlying data cardinality? Check the TypeScript type definition: 1:1 and 1:N relationships (`field: string`) → single-select; N:M relationships (`field: string[]`) → multi-select (`mode="multiple"`). A single-select on a many-to-many relationship forces unnecessary repeated operations.

**Common violations:** No batch operations; long list has no search; repeated actions require full workflow each time.

---

### 8. Aesthetic and Minimalist Design（简约设计）
> Every extra unit of information competes with relevant information.

**Inspection points:**
- Is the primary task visually dominant on the page?
- Are rarely-needed fields/options collapsed or moved to secondary views?
- Is there redundant information that could be removed?
- Is the visual hierarchy clear (most important → least important)?
- **Search area filter density (B2B-specific, ProTable):** Does the search/filter area use an appropriate mode for the data? When most columns lack `valueType`/`valueEnum`, a single global search box (`filterType: 'query'`) is preferred over per-column text inputs. A wall of identical text inputs competing for attention = violation.

**Common violations:** Dashboard cards all equal weight; form shows all fields including rarely-used ones; page has 3 competing CTAs.

---

### 9. Help Users Recognize, Diagnose, and Recover from Errors（容错）
> Error messages should be expressed in plain language, precisely indicate the problem, and constructively suggest a solution.

**Inspection points:**
- Do error messages explain WHAT went wrong + HOW to fix it?
- Are validation errors shown inline near the problematic field?
- Is there a way to recover unsaved work after a crash?
- Are network errors handled gracefully?

**Common violations:** "操作失败" with no reason; all validation errors at top of page far from fields; crash = all data lost.

---

### 10. Help and Documentation（人性化帮助）
> Even though it's better if the system can be used without documentation, it may be necessary to provide help.

**Inspection points:**
- Are complex fields/concepts explained via tooltip or inline help?
- Is there a help link or documentation accessible from the page?
- Is there onboarding/guidance for first-time users?
- Are error messages linked to relevant help content?

**Common violations:** Complex configuration has zero explanation; no tooltip on mysterious fields; help link goes to irrelevant generic docs.

---

## Report Template

Use this exact structure for the audit report:

```markdown
# Heuristic Audit Report

**Page/Feature:** [URL or description]
**Auditor:** design-heuristic-review
**Date:** [today]

## Executive Summary
- **Overall Score:** X/100
- **Critical Issues:** N
- **Moderate Issues:** N
- **Minor Issues:** N
- **Stage Fit:** Ready for next stage / Needs upstream rework

## Gate Decision
- **Can Advance:** Yes / No
- **Recommended Next Action:** `/pm-build-prototype` / `/pm-page-design` / `/pm-flow-design` / `/pm-create-prd`
- **Send Back To:** [earliest stage that should fix it]
- **Blockers:** [list or None]

## Per-Heuristic Scores

| # | Heuristic | Score | Severity |
|---|-----------|-------|----------|
| 1 | Visibility of System Status | ?/10 | |
| 2 | Match Between System and Real World | ?/10 | |
| 3 | User Control and Freedom | ?/10 | |
| 4 | Consistency and Standards | ?/10 | |
| 5 | Error Prevention | ?/10 | |
| 6 | Recognition Rather Than Recall | ?/10 | |
| 7 | Flexibility and Efficiency of Use | ?/10 | |
| 8 | Aesthetic and Minimalist Design | ?/10 | |
| 9 | Help Users Recognize, Diagnose, Recover | ?/10 | |
| 10 | Help and Documentation | ?/10 | |

## Detailed Findings

### Per Heuristic
**Violation:** [description]
**Evidence:** [screenshot ref, snapshot element, or text quote]
**Severity:** Critical / Moderate / Minor
**Backflow Stage:** `/pm-flow-design` / `/pm-page-design` / `/pm-build-prototype`
**Recommendation:** [specific fix]

## Root Cause Analysis

> Investigate-driven: each Critical/Moderate violation traced to its origin.

| Violation | Symptom | Root Cause | Category | Earliest Stage | Evolution Candidate? |
|-----------|---------|------------|----------|----------------|---------------------|
| [H#-desc] | [what user sees] | [why it exists] | Spec gap / Impl drift / Blind spot / One-off | `/pm-xxx` | Yes/No |

### Systemic Gaps Identified
- [gap]: [N] violations would be prevented by [proposed rule]

### Learnings Captured
- [key]: [insight] (confidence: N/10)
```

---

## Output Rules
1. Present the audit report to the user.
2. Ask: would you like me to prioritize the fixes?
3. If blockers exist, do NOT recommend direct entry into `/pm-create-prd`.
4. If the issue should have been prevented earlier, explicitly name the upstream stage that owns the fix.
5. Do NOT make code changes unless explicitly asked.
6. If the user asks to fix, treat each fix as an atomic change with before/after verification.

## Safety Rules
- Do not modify production pages without explicit permission.
- Do not report "violations" that are actually intentional design choices without first asking.
- Do not confuse this skill with `/design-review` (visual polish). Refer visual issues there.

## Completion Status Protocol
When done, report one of:
- **DONE** — Full audit completed, report delivered.
- **DONE_WITH_CONCERNS** — Audit completed but some heuristics could not be fully assessed (e.g. page behind auth).
- **BLOCKED** — Page not accessible or no context provided.
- **NEEDS_CONTEXT** — Need page URL or document to audit.

## Operational Self-Improvement
If you discovered a recurring usability anti-pattern worth remembering, log it:
```bash
~/.claude/skills/gstack/bin/gstack-learnings-log '{"skill":"design-heuristic-review","type":"operational","key":"usability-pattern","insight":"DESCRIPTION","confidence":N,"source":"observed"}'
```

---

## Appendix A: ProComponents / Ant Design Pro — Framework-Specific Checklist

This appendix encodes known footguns of ProTable, ProForm, ModalForm, and antd Modal when used in Ant Design Pro projects. Execute these checks on every page that uses ProComponents. **These are implementation-level concretions of the 10 heuristics above — if a check here fails, report it under the corresponding heuristic.**

### A1. ProTable Search Mode (→ H8 Aesthetic Design)

```markdown
- [ ] If `search` is `false`, flag: users have no way to filter the table (H7/H8).
- [ ] If `search` is `{}` (or `true`) AND the majority of columns lack `valueType`/`valueEnum`,
      flag: every column becomes a text input — overwhelming. Recommend `search={{ filterType: 'query' }}`.
- [ ] If `search={{ filterType: 'query' }}`, the table has a single global search box. Verify it's sufficient.
```

### A2. Modal Positioning & Props (→ H4 Consistency)

```markdown
- [ ] Every sub-modal (`width={640}` or similar) must have `centered` and `destroyOnClose`.
- [ ] Every modal MUST have a close mechanism: `onCancel` + either `footer={null}` (Modal+ProForm pattern)
      or submitter reset button (ModalForm pattern).
- [ ] When comparing modal implementations against a reference template:
      match the FULL prop set — `centered`, `width`, `destroyOnClose`, `styles.body`, `footer`.
      DO NOT cherry-pick props. A missing `centered` is a violation even if `width` matches.
- [ ] Modal `width` should be consistent across the same role: sub-modals 640, main modals wider.
      Mixed widths in the same role = inconsistency.
```

### A3. Select / Cascader Data Source (→ H1 Visibility)

```markdown
- [ ] For every `<Select>`, `<ProFormSelect>`, `<Cascader>`:
      trace the `options` prop to its source variable.
- [ ] If the source is a static constant (e.g. `mockCenters`, hardcoded array) AND the page also has
      dynamic data (useState, useRequest) that the options should derive from — flag as violation.
      Root cause pattern: `const options = mockXxx.map(...)` should be `const options = data.map(...)`.
- [ ] After a create/update/delete operation, verify the affected select options update accordingly.
```

### A4. Table Column Code-to-Label Mapping (→ H2 Real World Match)

```markdown
- [ ] For every ProTable column with a coded/enum/ID `dataIndex`:
      check for a `render` function, `valueEnum`, or `valueType: 'select'` with `fieldProps.options`.
- [ ] Cascader values displayed without label mapping: flatten the Cascader tree into a
      `Record<string, string>` map and use a `render: (_, r) => labelMap[r.field] || r.field`.
- [ ] Date fields: use `valueType: 'date'` or `render` with `dayjs` formatting.
```

### A5. Form Context Propagation (→ H6 Recognition)

```markdown
- [ ] When a sub-modal form is opened from a parent record (table row click, "add child" button):
      - Does the parent pass its ID/identifier to the child modal via props?
      - Is the parent-implied field pre-filled (`initialValues`) AND hidden (`hidden: true`)
        in the child form, so the user doesn't re-select it?
      - If the field is visible and requires manual selection → violation.
```

### A6. Selection Control Cardinality (→ H7 Flexibility)

```markdown
- [ ] For every `<ProFormSelect>` used for entity association:
      - Read the TypeScript interface for the field.
      - `field: string` → single-select (default, no `mode` prop needed).
      - `field: string[]` → multi-select (`mode="multiple"`). If missing, flag as violation.
- [ ] Cross-check the table column render: if the field is `string[]`, the render must use
      `.join(', ')` or similar to display multiple values.
```

### A7. Modal Implementation Pattern (→ H4 Consistency)

```markdown
- [ ] Identify the modal pattern used:
      A) ModalForm (ProComponents): has `onOpenChange`, `modalProps`, native `readonly`.
      B) Modal + ProForm (antd + ProComponents): has `open`, `onCancel`, `footer={null}`,
         manual `useEffect` for form lifecycle, `disabled` instead of `readonly`.
- [ ] Once the pattern is chosen, ALL modals on the page must use the SAME pattern.
      Mixing ModalForm and Modal+ProForm on the same page = violation.
- [ ] Pattern B specifics:
      - `destroyOnClose` on `<Modal>`, NOT on `<ProForm>`.
      - `footer={null}` on `<Modal>`, submitter on `<ProForm>`.
      - `scrollToFirstError` on `<ProForm>`.
      - Readonly mode: custom submitter render with close button, `disabled={readonly}`.
```

### A8. ProTable Pagination (→ H7 Flexibility)

```markdown
- [ ] Every ProTable should have `pagination={{ pageSize: 10, showSizeChanger: true }}`.
      `showSizeChanger: true` lets users switch between 10/20/50/100 per page.
- [ ] If the table has no pagination at all, flag: long lists become unscrollable.

### A9. Cross-Page Shared Pattern Consistency (→ H4 Consistency)

```markdown
- [ ] When auditing a multi-page module, check whether the same UI pattern is implemented
      consistently across all pages:
      - Form modal pattern (ModalForm vs Modal+ProForm) — same choice on every page?
      - Delete confirmation wording — same `title`, `okText`, `okType` across pages?
      - Empty state text — same `locale.emptyText` or custom empty render?
      - Loading state — same approach (Spin vs skeleton) across pages?
      - Button labels — "新增" vs "新建", "确定" vs "保存" — consistent across pages?
- [ ] If a shared component patterns catalog exists (from /pm-page-design Part C), use it
      as the reference standard. Any page that deviates = violation.
- [ ] If no catalog exists but patterns diverge across pages, flag the inconsistency and
      recommend which page's pattern should become the standard.
```

```bash
_TEL_END=$(date +%s)
_TEL_DUR=$(( _TEL_END - _TEL_START ))
rm -f ~/.gstack/analytics/.pending-"$_SESSION_ID" 2>/dev/null || true
~/.claude/skills/gstack/bin/gstack-timeline-log '{"skill":"design-heuristic-review","event":"completed","branch":"'$(git branch --show-current 2>/dev/null || echo unknown)'","outcome":"OUTCOME","duration_s":"'"$_TEL_DUR"'","session":"'"$_SESSION_ID"'"}' 2>/dev/null || true
if [ "$_TEL" != "off" ]; then
echo '{"skill":"design-heuristic-review","duration_s":"'"$_TEL_DUR"'","outcome":"OUTCOME","browse":"USED_BROWSE","session":"'"$_SESSION_ID"'","ts":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"}' >> ~/.gstack/analytics/skill-usage.jsonl 2>/dev/null || true
fi
if [ "$_TEL" != "off" ] && [ -x ~/.claude/skills/gstack/bin/gstack-telemetry-log ]; then
  ~/.claude/skills/gstack/bin/gstack-telemetry-log \
    --skill "design-heuristic-review" --duration "$_TEL_DUR" --outcome "OUTCOME" \
    --used-browse "USED_BROWSE" --session-id "$_SESSION_ID" 2>/dev/null &
fi
```
