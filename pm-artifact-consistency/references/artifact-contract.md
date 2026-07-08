# PM Artifact Consistency Contract

## Artifact Lifecycle

| Lifecycle | Meaning | Sync behavior |
| --- | --- | --- |
| draft | Work in progress | Auto-sync low-risk changes |
| active | Current working artifact | Auto-sync low-risk changes |
| frozen | Confirmed but not archived | Ask before changing |
| archived | Historical record | Report drift only |
| raw | Original source | Never modify by default |

## Fact Types

Use stable trigger names in frontmatter and indexes:

- `flow_order`
- `role_name`
- `system_name`
- `entity_relation`
- `status_enum`
- `field_definition`
- `branch_exception`
- `decision_point`
- `prompt_text`
- `online_offline_boundary`
- `scope_boundary`
- `pending_question`
- `page_field`
- `interaction_state`

## Minimal Frontmatter

```yaml
---
artifact_id: short-stable-id
artifact_type: 中文类型
lifecycle: active
owner_skill: pm-xxx
source_of_truth_for:
  - 中文事实类型
depends_on:
  upstream: []
  downstream: []
sync_triggers: []
---
```

## Sync Decision

Use this order:

1. Is the changed file a raw source? If yes, do not edit it; derive updates into PM artifacts.
2. Which fact changed?
3. Which artifact owns that fact?
4. Which downstream files express that same fact?
5. Are those downstream files active, frozen, archived, or raw?
6. Can the update be made as an exact local edit?
7. If yes, sync. If no, report and ask.

