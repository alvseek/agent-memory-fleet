# Close Worker

Close an open Claude Code worker. An agent that was started with `ask` first commits and pushes its own work and saves its memory.

## Arguments

`$ARGUMENTS`

A session ref, and optionally `--no-save`. Without a ref, run `einherjar workers` and take the worker that the user means. Ask when more than one fits.

## Procedure

1. Close it only when its task is finished, or when the user says so. An unfinished task can go on in the same session later, and a worker without work closes by itself after an hour, so there is no need to tidy up. By itself it saves memory only, and commits and pushes nothing.

   Closing an `ask` worker approves the commit and push of its own work. When the user wants the files looked at first, do that before you close it.
2. Run:

   ```sh
   einherjar close-worker <SessionRef>
   ```

   What happens first depends on the worker:

   | Worker | Before it closes |
   |---|---|
   | Started with `ask`, in a Git repository | Hermod's `project-wrap-up` in the mode `agent`: it commits and pushes the files it changed itself, in the repository of its folder and the submodules inside, and saves its memory. Files of others stay and are named. This can take some minutes |
   | Started with `ask`, outside a repository or with `--worker` | It saves its memory only |
   | Started with `spawn` or `shared-worker` | Nothing. It has no memory of its own, and its files stay uncommitted |

   This is so from client 0.6.0. When `einherjar close-worker --help` does not speak of pushing, the installed client is older: it saves memory only. Say so, and that the client needs an update.

   An ordinary push of the current branch needs no further answer. A forced push, a tag, another branch, a deploy or a deletion still comes back as a question.
3. Read the answer:

| Answer | What to do |
|---|---|
| `closed`, and the worker's report | Done. Tell the user what was pushed |
| `left in its folder, by whomever: ...` | Files or commits that stayed. Tell the user; they can be the user's own |
| It stays open, because it saved nothing | Read why. Try again, or ask the user whether to close it with `--no-save` |
| It stays open, because its work is not all pushed | Read why, for example a refused push. Have it solved with `einherjar ask <SessionRef>`, then close it again |
| It asks something | Decide as `ask-agent` describes, answer with `einherjar allow` or `deny`, wait for its reply, then close it again. It does not wrap up twice |
| It is working | Leave it, or stop it first when the user wants that: `einherjar stop <SessionRef>` |
| Closed already, but not saved | `einherjar wrap-up <SessionRef>` opens it again and saves |
| Closed already, with files left in its folder | It closed by itself. Tell the user. To commit and push its work, continue it with `einherjar ask <SessionRef>`, then close it |

`--no-save` closes at once: no commit, no push, and the work is not in the agent's memory. Use it for a failed try, or when the user says so. The conversation stays on disk either way, and `einherjar ask <SessionRef>` opens it again.

`einherjar wrap-up <SessionRef>` saves without closing. It saves memory only: committing and pushing wait until the worker is closed.
