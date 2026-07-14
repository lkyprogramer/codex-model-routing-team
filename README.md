# Codex Model Routing Team

[中文说明](README.zh-CN.md)

Keep one lead Codex agent responsible for planning, integration, and verification while routing independent work to explicit execution profiles. The skill supports native custom agents, Codex App background threads, and standalone CLI workers.

For non-trivial implementation with judgeable acceptance gates, the skill can optionally use an independent verification loop: a researcher resolves material unknowns, a maker implements, a fresh-context read-only verifier reruns the gates, and the lead integrates the evidence. Simple tasks do not pay this coordination cost.

## Base profiles

| Profile | Model | Thinking | Permission |
| --- | --- | --- | --- |
| `explorer` | `gpt-5.6-terra` | `high` | `read-only` |
| `worker` | `gpt-5.6-terra` | `xhigh` | `workspace-write` |
| `deep-worker` | `gpt-5.6-sol` | `high` / `xhigh` | task-derived |
| `default` | `gpt-5.6-terra` | `high` | `workspace-write` by default, may be narrowed |

Specialized custom agents take precedence. These four profiles are fallbacks for dynamic tasks, not a closed allowlist. Worker count follows independent work and coordination value; runtime thread limits remain safety boundaries rather than fixed task quotas.

## Execution surfaces

- Use native `spawn_agent` only when it exposes an explicit `agent_type` or equivalent profile parameter.
- Use Codex App background threads with explicit `model` and `thinking` when native profile binding is unavailable.
- In pure CLI environments, use `scripts/run_cli_worker.py` to launch an independent `codex exec` worker with an explicit model, reasoning effort, and sandbox.

Never treat `task_name` as proof that a custom agent was bound. The standalone CLI path prevents workers from silently inheriting a Sol Ultra parent configuration.

Example request:

```text
Use $codex-model-routing-team to implement this change, then create a fresh-context read-only verifier that independently reruns the acceptance gates.
```

## Install

```bash
npx skills add lkyprogramer/codex-model-routing-team -g -a codex --skill codex-model-routing-team -y
```

## CLI example

```bash
python3 scripts/run_cli_worker.py \
  --profile explorer \
  --cwd /absolute/project/path \
  --prompt-file /absolute/task-packet.md \
  --events /absolute/worker-events.jsonl \
  --last-message /absolute/worker-result.md
```

See [SKILL.md](SKILL.md) for the workflow and [references](references/) for routing, lifecycle, task packet, and validation rules.

## Validation

```bash
python3 -m unittest discover -s tests -v
python3 scripts/run_cli_worker.py --profile explorer --cwd . --prompt test --dry-run
```

## License

[MIT](LICENSE)
