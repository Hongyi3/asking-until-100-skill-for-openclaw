# Benchmark Notes

`asking-until-100` should be better than a generic "ask a few clarifying questions" prompt in two
ways:

1. It asks fewer redundant questions once the repo is known.
2. It escalates risky coding and build work into a report with explicit decision gaps.

## Public Eval Set

The repo keeps eight regression scenarios in
[tools/test_eval_scenarios.py](../tools/test_eval_scenarios.py):

| Scenario | Expected outcome |
| --- | --- |
| Greenfield coding | report mode, no accidental repo carry-over |
| Existing Python service | suppress environment and interface questions from repo signals |
| Existing frontend app | suppress runtime and interface questions from repo signals |
| Existing monorepo | preserve workspace/package-manager signals |
| Generic build failure | keep runtime/package-manager/CI questions open |
| GitHub Actions pipeline | suppress CI/deploy/log questions when the repo already answers them |
| Mixed manifests discovery | surface combined Python + Node tooling signals |
| Explicit `repo_root` | force repo context even when the prompt is sparse |

## Example Quality Delta

Fixture prompt:

```text
Implement invoice exports in this existing repo without breaking the current API contract.
```

Current repo-aware output:

```text
Repo signals: repo:detected, shape:api-service, runtime:python, package-manager:poetry, environment:python:>=3.11, interfaces:http-api
Missing dimensions: product_behavior, timeline, success_criteria
```

That means the report no longer burns questions on environment or interfaces, because those are
already observable.

## How To Re-run

```bash
pytest -q tools/test_eval_scenarios.py
python3 skill/asking-until-100/scripts/preview_question_report.py \
  "$(cat examples/prompts/coding-existing-repo.txt)" \
  --bundled-profile coding-strict \
  --cwd . \
  --repo-root examples/fixtures/python-service
```

When public output changes intentionally, update the matching golden files under `examples/golden/`.
