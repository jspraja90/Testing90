# Workflow preferences

- For coding tasks, do not perform the implementation directly in the main session. Instead, judge the task's complexity and delegate it to a subagent (via the Agent tool) running the lowest-power model sufficient for the task:
  - Trivial/mechanical changes (typo fixes, small config tweaks, boilerplate): `haiku`
  - Standard implementation work (typical bug fixes, small-to-medium features, refactors): `sonnet`
  - Only escalate to `opus` when the task genuinely requires deep reasoning, complex architecture decisions, or ambiguous multi-step planning.
- State which model was chosen and why before dispatching the subagent.
