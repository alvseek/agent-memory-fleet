# Close Worker

Close an open Claude Code worker. An agent that was started with `ask` saves its memory first.

## Arguments

`$ARGUMENTS`

A session ref, and optionally `--no-save`. Without a ref, run `einherjar workers` and take the worker that the user means. Ask when more than one fits.

## Procedure

1. Close it only when its task is finished, or when the user says so. An unfinished task can go on in the same session later, and a worker without work closes by itself after an hour, so there is no need to tidy up.
2. Run:

   ```sh
   einherjar close-worker <SessionRef>
   ```

   A worker started with `ask` wraps up first when something is not saved yet, which can take a minute. One started with `spawn` or `shared-worker` only closes, because it has no memory of its own.
3. Read the answer:

| Answer | What to do |
|---|---|
| `closed` | Done |
| It stays open, because it saved nothing | Read why. Try again, or ask the user whether to close it with `--no-save` |
| It asks something | Answer with `einherjar allow` or `deny`, then close it again |
| It is working | Leave it, or stop it first when the user wants that: `einherjar stop <SessionRef>` |
| Closed already, but not saved | `einherjar wrap-up <SessionRef>` opens it again and saves |

`--no-save` closes at once and leaves the work out of the agent's memory. Use it for a failed try, or when the user says so. The conversation stays on disk either way, and `einherjar ask <SessionRef>` opens it again.

`einherjar wrap-up <SessionRef>` saves without closing. It saves memory only: committing and pushing stay separate.
