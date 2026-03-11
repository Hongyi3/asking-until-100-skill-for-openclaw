# Config

## Discovery

Look for config in this order:

1. explicit user instructions in the current request
2. `.asking-until-100.yaml` in the repo or workspace root
3. a bundled profile from `assets/`
4. built-in defaults

Repo-local and explicit files may be partial overrides. Bundled profiles should remain complete.

## Core fields

```yaml
version: 1
model_assumptions:
  family: gpt-5.4
  reasoning_effort: xhigh
behavior:
  target_readiness: 100
  default_rigor: medium
  max_initial_questions: 4
  max_follow_up_questions: 2
  include_answer_options: true
  thought_provoking_ratio: 0.25
  report_for_high_rigor_coding: true
task_overrides:
  coding:
    rigor: high
    report_trigger: true
    required_dimensions: [goal, repo_state, architecture, product_behavior, environment, interfaces, constraints, success_criteria]
```

## Notes

- `model_assumptions` are tuning assumptions, not enforced runtime settings.
- `thought_provoking_ratio` should stay between `0.0` and `1.0`.
- Canonical task types are `coding`, `build`, `architecture`, `debugging`, `discovery`, and `general`.
- Canonical readiness dimensions are `goal`, `success_criteria`, `repo_state`, `architecture`, `product_behavior`, `environment`, `interfaces`, `constraints`, `runtime`, `package_manager`, `deploy_target`, `ci_provider`, `rollback`, `logs`, `evidence`, `boundaries`, `dependencies`, `tradeoffs`, `data_flow`, `scale`, `secrets`, and `timeline`.
- `required_dimensions` define what must be clarified before claiming strong readiness for that task.
- `report_trigger` means the task may escalate into the structured report format.
- Unknown bundled profile names or paths are load errors; they do not fall back silently.
