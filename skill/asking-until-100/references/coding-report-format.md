# Coding Report Format

For highest-rigor coding and project-build tasks, begin with a provisional ASCII project structure
under `Provisional Project Structure` and then emit sections in this order:

1. `Working Hypothesis`
2. `Architecture Questions`
3. `Product Questions`
4. `Constraint Questions`
5. `Decision-Critical Unknowns`

## Project structure rules

- Use an ASCII tree.
- Keep the tree plausible and minimal.
- Treat the structure as a proposal to validate, not a decision already made.
- Prefer common archetypes such as `full-stack`, `api-service`, `web-app`, `cli-tool`, and
  `monorepo`.

## Question rules

- Ask the architecture questions first because they change the shape of the implementation.
- Ask product questions next so the user can correct scope or behavior early.
- Ask constraint questions after that to flush out performance, delivery, security, and time-boxing
  issues.
