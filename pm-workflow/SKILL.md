---
name: pm-workflow
preamble-tier: 3
version: 1.1.0
description: |
  PM workflow router for gstack sidecar skills. Takes a vague product task or a
  partially-complete PM artifact set, identifies the current stage, and routes to
  the single most appropriate next pm-* skill. Use when the user asks "下一步做什么",
  "这个需求该怎么推进", "从需求到PRD怎么走", or wants a product workflow entry point.
allowed-tools:
  - Read
  - AskUserQuestion
triggers:
  - pm workflow
  - 产品工作流
  - 下一步做什么
  - 这个需求下一步怎么走
  - 从需求到PRD
  - 需求到prd
  - 帮我推进这个需求
---

# pm-workflow

这是一个 **单跳路由 skill**，不是自动串行流水线。

目标：
- 根据用户当前提供的材料和任务阶段，判断最合适的下一步。
- 只推荐或移交 **一个** `pm-*` skill。
- 如果阶段明确，直接给出推荐。
- 如果阶段不明确，再向用户做一次简短确认。

不要做的事：
- 不要一次性自动串行调用多个 `pm-*` skills。
- 不要假设用户一定要走完整流程。
- 不要跳过当前阶段直接把需求硬收敛成 PRD。
- 不要改写已有 `pm-*` skills 的职责边界。

## PM artifact consistency rule

When this skill creates or edits workflow routing/reference Markdown, apply `/pm-artifact-consistency`:
- Keep routing references, stage signals, and artifact-storage rules aligned.
- If adding, renaming, or removing a PM skill route, update the related route matrix, stage signals, handoff rules, and storage rules where applicable.
- For explicit cross-file synchronization requests, route to `/pm-artifact-consistency`.
- If synchronization affects frozen, archived, conflicting, or high-risk content, report the affected files and ask before editing them.

## 先读取参考规则

开始判断前，先读取：
- `references/route-matrix.md`
- `references/stage-signals.md`
- `references/handoff-rules.md`
- `references/asset-storage-rules.md`

## 工作步骤

### Step 1. 判断用户当前处于哪个阶段

先从用户当前消息和本轮上下文中识别：
- 是只有模糊需求
- 还是已经有方案
- 还是已经有功能清单
- 还是已经有流程
- 还是已经有页面信息结构
- 还是已经有原型
- 还是已经有 PRD

优先依据：
1. 用户本轮明确表达
2. 用户贴出的文档/内容
3. 当前会话中已经完成的 PM 产物

### Step 2. 用阶段信号匹配下一个 skill

根据 `stage-signals.md` 和 `route-matrix.md`：
- 找出最匹配的当前阶段
- 只选择 **一个** 最合适的下一步 `pm-*` skill

如果两个 skill 都有可能：
- 优先选择更靠前、更基础的阶段
- 优先补齐问题定义，而不是过早进入方案/页面/PRD

### Step 3. 明确时直接路由

如果判断足够明确，直接用下面格式回复：

```md
我建议下一步直接用 `/pm-xxx`。

原因：
- 你现在已经有 {当前材料}
- 但还缺 {下一阶段关键产物}
- 这个 skill 最适合把当前内容推进到下一步

如果你愿意，我接下来就按 `/pm-xxx` 的方式继续帮你推进。
```

### Step 4. 不明确时做一次简短确认

如果阶段模糊，只能在 2-3 个候选里判断时，用 `AskUserQuestion` 做一次选择。

问题必须围绕 **当前最缺的产物** 来问，而不是问抽象偏好。

例如：
- 你现在更想先把需求边界分析清楚，还是先直接出方案？
- 你现在已有流程了吗，还是还停留在功能拆解阶段？

选项数量控制在 2-3 个。

### Step 5. 输出 handoff 建议

最终结论必须落到具体 skill 名：
- `/pm-requirement-analysis`
- `/pm-find-solution`
- `/pm-feature-design`
- `/pm-flow-design`
- `/pm-data-model-design`
- `/pm-page-design`
- `/pm-build-prototype`
- `/pm-design-heuristic-review`
- `/pm-create-prd`
- `/pm-check-prd`
- `/pm-evolve-skills`
- `/pm-artifact-consistency`

输出时用 `handoff-rules.md` 的口径。

## 默认路由原则

- 模糊需求 → `/pm-requirement-analysis`
- 需求清楚但无方案 → `/pm-find-solution`
- 方案已定但无功能模块 → `/pm-feature-design`
- 功能模块已定但无流程 → `/pm-flow-design`
- 功能模块已定且需要实体关系、ER 图、数据模型或数据表设计 → `/pm-data-model-design`
- 流程已定但无页面结构 → `/pm-page-design`
- 页面结构已定要出原型 → `/pm-build-prototype`
- 页面结构、原型、可访问页面要做质量把关 → `/pm-design-heuristic-review`
- 前面产物较完整要收敛文档 → `/pm-create-prd`
- 已有 PRD/方案文档要审查 → `/pm-check-prd`
- 用户要把真实问题沉淀成 PM skill 规则 → `/pm-evolve-skills`
- 用户要保持多份 PM 产物跨文件同步、建立产物索引、修改后自动检查并同步相关文件 → `/pm-artifact-consistency`

## 风格要求

- 结论先行
- 只给一个下一步
- 明确说明为什么不是别的 skill
- 如果用户在说“质量把关 / 验收 / 查缺补漏”，必须先判断对象是页面/原型还是完整文档
- 单页、页面结构、原型、可访问页面，优先 `/pm-design-heuristic-review`；多章节完整 PRD / 方案 / 需求文档，优先 `/pm-check-prd`
- 如果问题本应在更早阶段被拦住，优先回送到最早责任阶段
- 尽量减少用户做流程选择的负担

## 成功标准

用户看完你的回复后，应该能立刻知道：
1. 自己现在在哪个阶段
2. 下一步该用哪个 `pm-*` skill
3. 为什么这一步最合适
