# Shared Worker

Give a quick task to this machine's one shared worker: a look-up, a small check, a small edit. It takes the place of a subagent. Its Claude stays open, so the next task starts at once, in a session of its own that knows nothing of the task before.

Use `/spawn` when the task is long, when several run at the same time, or when the shared worker is busy. Use `/ask-agent` when the work belongs to an agent with a memory. A question that you can answer yourself with one or two quick checks needs no worker.

## Arguments

`$ARGUMENTS`

The task, and optionally `--folder <path>`, `--model <value>`, `--effort <level>` or `--worker <file>`. Ask what the task is only when it was not given.

## 1. Send the task

```sh
einherjar shared-worker --claude --folder "<project>" --theme "<short label>" --prompt "<complete task>"
```

- The worker knows only what the prompt says. Name the files or the question, and what the answer should look like.
- `--folder` is where it may read and write. Left out, it is the current folder.
- Run it through your platform's background task that reports completion, as `delegate-agent` describes, so that you can go on.
- If `einherjar shared-worker --help` is unknown, the installed client is older than 0.5.0: report that it needs an update.

**It refuses while it works.** There is only one. Use `/spawn` for the second task; do not wait or retry in a loop.

## 2. Read what comes back

An answer, or a question: see "What an open worker can answer" in `ask-agent`. The first line is the session ref.

## 3. Follow up

```sh
einherjar ask <SessionRef> --prompt "<follow-up>"
```

This stays in the same conversation. A new `shared-worker` task puts that conversation away; `ask` with its ref still continues it later, in a worker of its own.

## Ending

Nothing has to be closed. It closes after an hour without work, saves no memories, and commits and pushes nothing. To close it now, follow `close-worker`.
