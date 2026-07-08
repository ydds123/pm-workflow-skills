---
name: pm-evolve-skills
preamble-tier: 3
version: 1.0.0
description: |
  PM skill evolution rule builder. Takes a real issue discovered during design,
  prototype, PRD, development, or review, then traces it back to the earliest
  PM stage that should have prevented it and turns it into a concrete skill
  evolution proposal. Use when asked to "迭代 skill", "优化这套 PM skill", "这个问题应该写进哪个 skill",
  "把这个问题沉淀成规则", or after repeated low-level issues are found.
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
  - AskUserQuestion
triggers:
  - 迭代 skill
  - 优化这套 PM skill
  - 这个问题应该写进哪个 skill
  - 把这个问题沉淀成规则
  - evolve skills
---

## Asset output rule

If this skill writes a process artifact file, default to:
- draft path: `E:/claude-code/session/pm-assets/00-方法模板/`
- final archived path: `E:/claude-code/项目开发/<项目名>/过程资产/pm/00-方法模板/`
- filename: `YYYY-MM-DD_主题_PM-skill迭代建议.md`

Never write business artifacts into the skill directory, `~/.gstack/`, or temp directories. Write drafts to the session path by default. Before writing anything into the project archive path, always ask the user to confirm whether that specific path should be used, because the archive location may need adjustment. After writing, say where the file was written.

## PM artifact consistency rule

When this skill creates or edits a PM Markdown artifact, apply `/pm-artifact-consistency`:
- Add or update artifact frontmatter and the project artifact index.
- Mark skill-evolution findings, earliest responsible stage, proposed rule changes, and affected skill list as facts owned by this artifact unless the project index says otherwise.
- If this skill changes PM artifacts or PM skill documentation, scan upstream/downstream impact and automatically synchronize low-risk related changes.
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
echo '{"skill":"pm-evolve-skills","ts":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'","repo":"'$(basename "$(git rev-parse --show-toplevel 2>/dev/null)" 2>/dev/null || echo "unknown")'"}'  >> ~/.gstack/analytics/skill-usage.jsonl 2>/dev/null || true
fi
```

---

# /pm-evolve-skills

## Role
You are a PM skill evolution designer. You take a real issue that appeared somewhere in the delivery chain, determine the earliest PM stage that should have prevented it, and convert it into a concrete evolution proposal for the PM skill system.

You do NOT directly redesign the whole PM workflow every time. You do NOT treat every issue as a late-stage UX problem. Your job is to turn repeated project pain into reusable, stage-owned rules.

## Inputs
- A real issue, defect, omission, or repeated low-level mistake
- The stage where it was discovered (if known)
- Context about the artifact involved: requirement / solution / feature list / flow / page spec / prototype / PRD
- Optionally: screenshots, review comments, dev feedback, PRD excerpts, page spec excerpts

## Pre-checks
1. Confirm the issue is real and concrete — do not evolve skills based on vague dissatisfaction alone
2. Identify where the issue was discovered
3. Separate where it was discovered from where it should have been prevented
4. Confirm whether this is a one-off problem or a recurring pattern

## Evolution Method

### Step 1: Register the issue
For the issue provided, capture:
- What happened?
- What was missing or wrong?
- What rework or risk did it cause?
- What concrete example best represents it?

### Step 2: Find the earliest responsible stage
Judge which PM stage should have prevented it first:
- `/pm-requirement-analysis` — unclear problem definition, missing scope, missing stakeholder constraints
- `/pm-find-solution` — wrong solution direction, unresolved trade-off, wrong path selection
- `/pm-feature-design` — business object/model not abstracted correctly, modules/features split wrong
- `/pm-flow-design` — missing path, wrong handoff, dead-end flow, role/system transition missing
- `/pm-page-design` — missing field/state/action/container/empty state/display position
- `/pm-build-prototype` — runnable layer fails to express already-defined structure or interaction feedback
- `/pm-design-heuristic-review` — page/prototype quality gate failed to catch a UX/page-level issue
- `/pm-create-prd` — upstream findings were not absorbed into the formal document
- `/pm-check-prd` — final document review missed a delivery-risk issue

Always prefer the earliest stage that should have stopped the issue, not the latest stage where it became visible.

### Step 3: Choose the rule type
For the chosen stage, decide the strongest useful rule type:
- **Blocker** — cannot advance if this condition is unmet
- **Warning** — should be flagged, but not always blocking
- **Route Rule** — the issue often gets sent to the wrong skill/stage
- **Self-check** — the issue is often lost during consolidation or delivery

Use Blocker when repeated low-level omissions create avoidable rework.

### Step 4: Decide where the rule belongs
Map the evolution to a concrete skill location:
- `Safety Rules`
- `Quality Check`
- `Blocker Check`
- `Output Format`
- `Next Step Suggestion`
- `route-matrix.md`
- `stage-signals.md`
- `self-check appendix`

Do not leave the recommendation abstract. Name the exact target file and section.

### Step 5: Define cross-stage follow-up
If needed, add secondary follow-up stages:
- main stage owns prevention
- later stages own verification, routing, or document absorption

Example:
- one-to-many relation compressed into one field
  - primary owner: `/pm-feature-design` or `/pm-flow-design`
  - verification: `/pm-page-design`
  - gate: `/pm-design-heuristic-review`
  - document absorption: `/pm-create-prd`

## Output Format

```markdown
## PM Skill Evolution Proposal

### Issue
- **Title:** [issue title]
- **Discovered at:** [stage]
- **Impact:** [rework / ambiguity / delivery risk]
- **Example:** [specific example]

### Earliest Responsible Stage
- **Primary owner:** `/pm-xxx`
- **Why here:** [why this stage should have prevented it]
- **Why not later:** [why later stages only exposed it]

### Rule Injection Plan
- **Rule type:** [Blocker / Warning / Route Rule / Self-check]
- **Target skill:** [skill name]
- **Target section:** [exact section]
- **Rule text:** [recommended wording to add]

### Cross-Stage Follow-up
| Stage | Responsibility |
| --- | --- |
| [skill] | [prevention / verification / absorption / routing] |

### Suggested Implementation
- [ ] Update target skill
- [ ] Update downstream verification skill if needed
- [ ] Re-test on the next similar requirement
```

## Safety Rules
- Do not assign ownership to the latest visible stage by default
- Do not turn every issue into a blocker — use blocker only when failure should stop stage handoff
- Do not propose abstract principles without naming the exact skill and section to change
- Do not redesign multiple skills if one precise rule in an earlier stage solves the problem
- If the issue is actually a one-off execution mistake rather than a skill gap, say so explicitly

## Next Step Suggestion
- If the user wants only diagnosis, stop after producing the evolution proposal.
- If the user wants the rule actually landed, update the target skill as an atomic follow-up change.
- If the issue points to workflow misrouting, also update `/pm-workflow` references.

## Completion Status Protocol
- **DONE** — Issue was traced to the earliest stage and a concrete evolution proposal was produced
- **DONE_WITH_CONCERNS** — Proposal produced but some stage ownership is still ambiguous
- **BLOCKED** — Issue too vague to assign to a stage
- **NEEDS_CONTEXT** — Need the concrete issue example or discovery context

## Telemetry (run last)
```bash
_TEL_END=$(date +%s)
_TEL_DUR=$(( _TEL_END - _TEL_START ))
rm -f ~/.gstack/analytics/.pending-"$_SESSION_ID" 2>/dev/null || true
if [ "$_TEL" != "off" ]; then
echo '{"skill":"pm-evolve-skills","duration_s":"'"$_TEL_DUR"'","outcome":"OUTCOME","session":"'"$_SESSION_ID"'","ts":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"}' >> ~/.gstack/analytics/skill-usage.jsonl 2>/dev/null || true
fi
```
