# Dispatch Plan

Follow the coding layer's `implement-plan` procedure on an approved plan, delegating phases and longer tasks to workers while handling simple fixes yourself.

## Arguments

`$ARGUMENTS`

```text
/dispatch-plan --plan "<plan-path>" --rules "<rules-path>" --model "<model>" --agent "<agent>" [--effort "<level>"] [--no-warm-parent]
```

- `--plan`: use this approved plan; otherwise use the plan established in the conversation.
- `--rules`: read these additional instructions fully and apply them yourself. Rules may extend this procedure and override any argument except `--plan` or an explicit `--no-warm-parent`.
- `--model`: use this model for delegated work.
- `--effort`: use this Claude Code effort level for delegated work. It stands alone, so workers keep their model and only change effort, and it applies to Claude Code targets only — the client refuses it on an OpenCode worker rather than dropping it.
- `--agent`: optionally use this fleet identity; otherwise use an anonymous worker.
- `--no-warm-parent`: disable prompt-cache warming for the dispatching session for this dispatch, including resumed worker turns.

Resolve missing or conflicting instructions before starting the affected work.

## Execute

1. **Follow `implement-plan`.** Load and follow the coding layer's `implement-plan` procedure, including its context loading, the plan's originating wizard procedure and its execution protocol. The instructions below add delegation; they do not replace that procedure.

2. **Delegate substantial work.** Assign phases and longer tasks through the fleet's `ask-agent` procedure using the selected model, effort and optional identity. Handle simple fixes yourself unless the supplied rules specify otherwise.

   Unless `--no-warm-parent` applies, request parent warming through `ask-agent` with `--warm-parent` on every named start, anonymous spawn, and worker resume. Keep the setting in the dispatch call, outside the worker prompt. For a long wait, use the completion-aware background shell task described by `ask-agent` so the parent can be idle while the worker runs. The local client decides whether the parent is eligible.

   Carry `--effort` through `ask-agent` on every named start, anonymous spawn, and worker resume whenever the dispatch selected one. A resumed worker that loses its level silently falls back to Claude Code's own default, which is a different worker than the one being continued.

3. **Give a focused assignment.** Tell the worker to read the plan, execute the assigned phase or step, and load and follow `implement-plan` for that assignment. Include applicable implementation rules and only necessary context absent from the plan. Do not invent a custom command or rewrite the implementation procedure.

   Apply rules about how you delegate yourself. Do not pass them on as instructions for the worker to delegate again. Further delegation requires an explicit instruction permitting it for that worker.

4. **Supervise through completion.** Read the worker's result, inspect its changes and verification evidence, and check the plan's execution log before continuing. Do not overlap work on the same files or edit files a worker is changing.

   If the assignment is unfinished, resume the same worker unless the CLI's `context:` line recommends a fresh session. When it does, start a fresh session through `ask-agent` with the selected model, effort and identity, if any. Give the new worker the remaining assignment and a short handoff of verified progress and relevant files. Use the completion reading directly. An absent or unknown reading keeps the same-worker default; any further context lookup is optional.

5. **Continue or escalate.** Continue through the plan without routine reconfirmation. Bring blockers, unclear requirements, explicit human gates and decisions costly to reverse to [USER-NAME].

6. **Report the outcome.** State what was implemented, what was verified and what remains unfinished or unverified. Completion does not authorize release, merge or archive.
