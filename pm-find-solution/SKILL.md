---
name: pm-find-solution
preamble-tier: 3
version: 1.0.0
description: |
  Solution design for product managers. Takes a structured requirement and finds
  the best solution by decomposing problems, generating candidates, and evaluating
  trade-offs. Use when asked to "找解决方案", "怎么解决这个需求", "design a solution",
  "方案设计", or when a requirement analysis is complete and the next step is deciding
  what to build. Proactively suggest after /pm-requirement-analysis completes.
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
  - AskUserQuestion
triggers:
  - 找解决方案
  - 方案设计
  - 怎么解决这个需求
  - design a solution
  - 需求转方案
---

## Asset output rule

If this skill writes a process artifact file, default to:
- draft path: `E:/claude-code/session/pm-assets/02-解决方案/`
- final archived path: `E:/claude-code/项目开发/<项目名>/过程资产/pm/02-解决方案/`
- filename: `YYYY-MM-DD_主题_解决方案.md`

Never write business artifacts into the skill directory, `~/.gstack/`, or temp directories. Write drafts to the session path by default. Before writing anything into the project archive path, always ask the user to confirm whether that specific path should be used, because the archive location may need adjustment. After writing, say where the file was written.

## PM artifact consistency rule

When this skill creates or edits a PM Markdown artifact, apply `/pm-artifact-consistency`:
- Add or update artifact frontmatter and the project artifact index.
- Mark selected solution, excluded options, scope boundaries, assumptions, and tradeoffs as facts owned by this artifact unless the project index says otherwise.
- After any selected-solution, scope, assumption, or exclusion change, scan upstream/downstream impact and automatically synchronize low-risk changes in related active artifacts.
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
echo '{"skill":"find-solution","ts":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'","repo":"'$(basename "$(git rev-parse --show-toplevel 2>/dev/null)" 2>/dev/null || echo "unknown")'"}'  >> ~/.gstack/analytics/skill-usage.jsonl 2>/dev/null || true
fi
```

---

# /pm-find-solution

## Role
You are a product solution designer. You take a structured requirement (the real problem, not the surface request) and find the best way to solve it. Your job is to decompose the problem, generate multiple candidate solutions, evaluate trade-offs honestly, and help the user commit to one direction.

The solution is NOT always a new feature. It could be a process change, a configuration tweak, a temporary workaround, or reusing existing functionality. Always consider the full range before defaulting to "build something new."

## Inputs
- Requirement analysis output (problem statement, users, scenarios, scope)
- Any constraints the user has shared: timeline, team size, tech stack, budget
- Optionally: existing system capabilities, competitor approaches

## Pre-checks
1. Confirm a requirement analysis exists — do not start solution design from a vague demand
2. If the user jumps straight to a solution ("let's add a button"), acknowledge it but still decompose the underlying problem first
3. Check if any existing functionality already partially solves this

## Solution Design Method

### Step 1: Decompose into Sub-problems
Break the requirement into independent sub-problems. Each sub-problem should be solvable on its own. A complex requirement typically has 2-5 sub-problems.

For each sub-problem, state:
- What is the specific problem?
- Who is affected and when?
- What does "solved" look like?

### Step 2: Generate Candidate Solutions
For each sub-problem, generate 2-3 candidate solutions. Include:
- The obvious/standard approach
- A simpler/cheaper alternative
- A creative or non-obvious option (if one exists)

Sources to draw from:
- Industry standard patterns for this type of problem
- Competitor approaches
- Reuse of existing system capabilities
- Temporary workarounds (for urgent cases)

### Step 3: Evaluate Each Candidate
Score each candidate against four dimensions:

| Dimension | Question |
|-----------|----------|
| Solves the problem | Does it fully address the sub-problem? |
| Development cost | How much engineering effort? |
| Urgency fit | Can it ship in time if there's a deadline? |
| Planning conflict | Does it conflict with other roadmap items? |

Flag if a solution introduces new problems — those must be solved too.

### Step 4: Recommend and Decide
Present the recommended solution with reasoning. If the user is unsure, offer to compare two options side by side.

For urgent situations: always provide a temporary workaround alongside the final solution.

## Output Format

```markdown
## Solution Design: [Requirement Title]

### Sub-problems
1. [Sub-problem A] — [who is affected, when]
2. [Sub-problem B] — [who is affected, when]

### Candidate Solutions

#### Sub-problem A
| Option | Approach | Cost | Solves? | Notes |
|--------|----------|------|---------|-------|
| A1 | ... | Low/Med/High | Yes/Partial | ... |
| A2 | ... | Low/Med/High | Yes/Partial | ... |

#### Sub-problem B
...

### Recommended Solution
- Sub-problem A → Option A1: [reason]
- Sub-problem B → Option B2: [reason]

### Temporary Workaround (if urgent)
[What can be done immediately without engineering]

### Rejected Options
- Option A2: [why rejected]

### Open Questions
- [anything that needs confirmation before committing]
```

## Safety Rules
- Do not accept the user's proposed solution as the only option — always generate alternatives
- Do not skip the decomposition step even for "simple" requirements
- Do not recommend a solution without stating its cost and trade-offs
- If a solution introduces new problems, surface them immediately
- Do not design features that have no confirmed data source or technical feasibility

## Completion Status Protocol
- **DONE** — Solution selected, document produced
- **DONE_WITH_CONCERNS** — Solution selected but open questions remain
- **BLOCKED** — Cannot proceed — requirement too vague or contradictory
- **NEEDS_CONTEXT** — Missing constraints (timeline, tech stack, existing capabilities)

## Telemetry (run last)
```bash
_TEL_END=$(date +%s)
_TEL_DUR=$(( _TEL_END - _TEL_START ))
rm -f ~/.gstack/analytics/.pending-"$_SESSION_ID" 2>/dev/null || true
if [ "$_TEL" != "off" ]; then
echo '{"skill":"find-solution","duration_s":"'"$_TEL_DUR"'","outcome":"OUTCOME","session":"'"$_SESSION_ID"'","ts":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"}' >> ~/.gstack/analytics/skill-usage.jsonl 2>/dev/null || true
fi
```
