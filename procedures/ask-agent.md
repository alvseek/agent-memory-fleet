# Ask Agent

Send a blocking consultation request to a named agent, an existing session, or an anonymous worker. The fleet client records the consult and returns its reply. Only a new named target receives the served coding awakening. The calling agent constructs the prompt and sends it without redundant user confirmation.

A consult and a delegation use the same blocking client turn. This procedure waits directly; `/delegate-agent` runs it through a completion-aware platform background task. Use this form when the next step depends on the answer.

## Before you start

Two things must be true on this machine, and neither is checked by the consult itself:

- **The client is installed.** Read the install resource this server serves —
  `resource://client/install` as an MCP resource, or the `read_resource("client-install")` tool —
  and follow it: it reports the current wheel URL, its hash and the exact
  `uv tool install --force` command for this deployment. Install from that URL, never from a
  repository. If `einherjar` is missing from `PATH`, report the instruction you read instead of
  proceeding.
- **This machine is signed in.** `einherjar login` opens the browser at `auth.lok.quest`, returns to `http://127.0.0.1:8123/callback`, and asks for consent explicitly: the issuer withholds `offline_access` without that prompt, so consent is what makes it issue a refresh token. The client keeps that token and renews the access token on its own; sign in again only when the stored credential has expired or been revoked. A `401` therefore means the stored sign-in is no longer usable: sign in again. It does not abort the consult itself — it only leaves the row untracked until the next signed-in call.

`einherjar install --harness claude|opencode` is the one-time setup per harness: it registers the MCP server that serves this procedure and removes the skills the old installer left. No copy of these procedures is installed anywhere.

## Arguments

`$ARGUMENTS`

- `/ask-agent [Name|SessionRef]` → Construct structured prompt, then send to the target agent
- `/ask-agent` → Plain `/spawn` without identity; ask for the task only if it is missing

An omitted target is not an error and does not prompt for an identity. Follow `spawn` with the task and requested model; do not treat a task description as an agent name.

---

## Procedure

### Step 1: Resolve Target

If `dispatch-plan` requested `--warm-parent`, remove it from the target and keep it as a separate option for the local command. The explicit `--model` still selects the worker. Ordinary consults do not request warming.

Parse the argument:
- If no identity or session ref was supplied, use anonymous spawn with no awakening.
- If it is a session ref, this is a **resume**. A UUID (`xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`) is a Claude Code session; a `ses_...` value is an OpenCode session. The ref's own shape decides which platform the turn goes to.
- If it's a name (e.g., "Backend Django", "Software Architect"), this is a **new awakening**. The client starts a new session on the platform detected from your environment: OpenCode sets `OPENCODE=1`; Claude Code sets `CLAUDECODE=1`. `EINHERJAR_PLATFORM=claude|opencode` overrides the detection.

A name is lower-cased and hyphenated into a domain — `Software Architect` becomes `software-architect` — and that domain is what the teammate is awakened as. The client does not check a roster: the memory server is the authority on whether an agent exists, and a wrong domain fails at awakening rather than returning a polite error. When you do not know the names, `/load-fleet` reads the roster first.

Also check if `$ARGUMENTS` contains `--model <value>` or `--effort <level>`. Extract each as `MODEL=<value>` and `EFFORT=<level>`, and strip both from the name/ref portion before resolving the target. Examples:
- `"Backend Django --model opus --effort high"` → TARGET=`Backend Django`, MODEL=`opus`, EFFORT=`high`
- `"3f8a2b1c-... --model sonnet"` → TARGET=`3f8a2b1c-...`, MODEL=`sonnet`, EFFORT=`""`
- `"Backend Django"` → TARGET=`Backend Django`, MODEL=`""`, EFFORT=`""`

Without an explicit model, ordinary calls retain the existing platform defaults: the fleet's OpenCode model or Claude Code's own default. An explicit OpenCode alias must map through `EINHERJAR_MODEL_<ALIAS>` to a qualified `provider/model`; unmapped or invalid mappings fail visibly, never silently default. Carry a requested model and effort on each resume. `/dispatch-plan` requires an explicit resolved model.

`--effort` is Claude Code's own level, whatever its `--effort` accepts on the installed release. It is independent of the model, so a target can keep its default model and still be given one. Claude Code only: the client refuses it on an OpenCode target instead of dropping it, so do not pass it to a `ses_...` session or on a machine whose turn resolves to OpenCode.

The mapping key uppercases the alias and replaces hyphens with underscores, leaving dots unchanged. Prefer a simple alias like `flash` or a qualified model. For a dotted alias in PowerShell, use the braced variable form, for example `${env:EINHERJAR_MODEL_DEEPSEEK_V4.1_FLASH} = 'opencode-go/deepseek-v4.1-flash'`.

`--worker <file>` names a Claude Code worker definition. Extract it the same way. It applies to an anonymous start or a Claude Code session ref, never to an agent name or a `ses_...` ref; the client refuses those. Carry it on every resume. An explicit `--model` or `--effort` wins over the file.

### Step 2: Construct Structured Prompt

Fill this template based on the current task context. All fields are required:

```
## Theme
[Short label for the fleet registry — e.g., "user auth patterns", "DB schema review"]

## Context
[What you're working on and why you need this agent's expertise]

## Request
[Specific question or task — what exactly you need from the target agent]

## Expected Output
[What format/detail the response should be in]
```

Do NOT send vague or open-ended prompts. Be specific about what you need and what the response should look like.

For long or multiline tasks, write the structured prompt to a task file and pass a short single-line prompt naming its absolute path. Windows command shims may truncate multiline arguments even when quoted. Verify that the worker read the whole file.

### Step 3: Execute

Run the fleet client (blocking):

```bash
einherjar ask "[Name|SessionRef]" --prompt "[structured prompt]" --theme "[theme]" [--model <value>] [--effort <level>] [--worker <file>]
```

With no target, run `einherjar spawn --prompt "[structured prompt]" --theme "[theme]" [--model <value>] [--effort <level>] [--worker <file>]` instead. Set the shell tool's working directory to the project.

When parent warming was requested, check `einherjar ask --help` for a named start or resume, or `einherjar spawn --help` for an anonymous start. Append `--warm-parent` to the selected local command only if that help lists the flag. If the check fails or the flag is absent, run the ordinary command once. Never retry a launched worker to remove the flag. Keep the request and parent metadata out of the worker prompt.

Check the same help before appending `--effort`, but do not treat its absence the same way. Dropping warming costs a cache miss; dropping effort changes what the worker does. So if that check fails, or the help does not list the flag, the installed client needs installing from the current wheel — report that and do not start the worker without the level that was asked for. The same holds for `--worker`: without it the worker would be a full session.

**Claude Code workers stay open.** Each has its own Claude, which waits after an answer and takes the next message at once. From client 0.5.0, `ask` and `spawn` also take:

- `--folder <path>`: where the worker may read and write. Left out, it is the current folder. On a session ref it moves the worker there, with its conversation; it then has to ask for the old folder.
- `--interrupt` (`ask` with a ref): the new prompt takes the place of what the worker is doing. Without it, a message to a busy worker is refused.

OpenCode workers have neither: they run once for each message.

**Waiting is not a task deadline.** For long-running work, use a completion-aware platform background task when available, following `delegate-agent`. Keep the Einherjar command blocking inside that task, and check the platform's timeout behavior: moving it to the background does not necessarily remove its time limit. Do not impose a short shell timeout merely because it is the default. Without a completion-aware task facility, use a suitable supported timeout for blocking work.

The client records the turn then runs it; when execution returns, success prints the session ref, envelope (platform, status, byte count, timings and log path) and reply. The ref is not streamed before the blocking runner returns. Failure is reported as an error; a registry outage buffers tracking without stopping work. Use a short stable theme; on OpenCode it also titles a new session.

### Step 4: Read the Reply

Use the target agent's response to continue your work, and keep the ref from the first line (a UUID on Claude Code, `ses_...` on OpenCode). Resuming that ref with `/ask-agent [SessionRef]` sends a new prompt to the same session and records a new row; earlier rows are not overwritten. Every turn also appends its reply to that ref's log, so `einherjar result <ref>` reprints the last turn later, and `einherjar result <ref> --full` reprints every reply the session has produced.

Use the current command result to judge this turn. `result` prefers a historical envelope if present and otherwise reads the reply log; an old envelope can predate a later blocking resume. Do not run overlapping turns against one ref. Process success alone does not establish task completion.

### What an open worker can answer

The command also returns, with exit code 0, when the worker **asks for permission** or was **interrupted**. A question looks like this:

```
ref:        <SessionRef>
status:     asks for permission, and waits
question:   Write: C:/Work/other/login.ts
reason:     Path is outside allowed working directories
folder:     C:/Work/other
behind it:  2 more, shown once this is answered
answer:     einherjar allow <SessionRef> <Question>   or   einherjar deny <SessionRef> <Question> "<reason>"
```

`<Question>` is the id of this one question. A worker can have several open at once; they are shown one after the other, and the line `behind it` is there only when more wait.

This is so from client 0.7.0. When the line `answer:` names no id, the installed client is older: it shows only one of several open questions, and a yes can then reach another one than the one you read. Say so, and that the client needs an update.

The worker waits, without a limit. Nothing counts as a yes but `allow`. It asks before it touches a folder outside its own, and before commands such as push, deploy, publish, delete and database changes.

1. **Decide.** Say yes yourself only when the user's request clearly includes it. Bring everything else to the user, and everything that is hard to undo: run `einherjar ask-user <SessionRef> <Question>`, then ask them, one question at a time and with the worker's name.
2. **Answer** with `einherjar allow <SessionRef> <Question>` or `einherjar deny <SessionRef> <Question> "<reason>"`, as the question names them. Like `ask`, both wait for what the worker says next, so run them the same way. That can be the next question: decide it by itself, since a yes covers only the one that was shown.
3. **Refused, nothing was answered**: that question is no longer the open one. Run `einherjar wait <SessionRef>` and decide what it shows. Never repeat a yes with a new id unread.

A yes to a folder holds until the worker is closed. A yes to a command holds for that one time.

| To | Run |
|---|---|
| See this machine's workers, their tasks and questions | `einherjar workers` |
| Give a busy worker another instruction | `einherjar ask <SessionRef> --interrupt --prompt "..."` |
| Stop one worker, or all; they stay open | `einherjar stop <SessionRef>`, `einherjar stop --all` |
| Wait again after your waiting was cut off | `einherjar wait <SessionRef>` |
| Read a worker's conversation | `einherjar read <SessionRef>` |

**Continue or start new.** Continue an unfinished task with its ref, also when the worker is closed. Start a new worker for a new task, and for one that was finished and saved. "Ask the same one" from the user always continues.

**If waiting is interrupted, recover before resuming.** An open Claude Code worker goes on when the command that waits for it ends: `einherjar workers` shows its state, and `einherjar wait <SessionRef>` gets its answer. On OpenCode, a killed Einherjar process or timed-out wait request does not prove the worker stopped. Inspect the existing worker session and recover its result before sending another turn. A recovery request may have its own timeout, independent of the shell timeout; increasing the shell timeout alone does not extend that request's limit.

## Ending the Session

When the turn returns, its row is closed `completed`, or `failed` with the harness's error attached.

A Claude Code worker stays open. When its task is finished and the user is satisfied, close it with `/close-worker`: the agent first commits and pushes its own work and saves its memory. A worker that nobody uses closes by itself after an hour. It then saves its memory only and pushes nothing; `einherjar workers` names what was left in its folder.

Two commands cover the rest:

- **`einherjar sessions [--status active|completed|failed] [--project <name>]`** lists your recorded consults, one line each as ref, platform, status, theme, machine label. An empty list is a normal answer and prints `no recorded consults`.
- **`einherjar wrap-up <ref>`** lets that teammate save its memory now and leaves it open, for example between two tasks. It commits and pushes nothing. It is recorded as its own row themed `wrap-up`.

Do not request identity memory wrap-up for an anonymous spawned session. Keep any explicit human approval or STOP gate in the assigned task.

## When It Goes Wrong

- **`401` or "authentication required"** — the token expired. The consult still ran and its reply is already in front of you: a `401` affects tracking, not the turn. Run `einherjar login` to restore tracking and replay the buffered row, then check the row's status. Do not repeat the consult for this reason — repeating one that already completed duplicates the work.
- **The turn fails immediately** — the client prints the harness's stderr and closes the row `failed`. `einherjar sessions --status failed` finds that row again. A missing harness on `PATH` and a model the harness refuses both look like this.
- **The reply never comes** — the client waits up to five minutes for a sign-in callback only at login; a consult waits for the turn itself, so a hung turn is a hung harness. Check the ref with `einherjar sessions` before assuming the row was never written.

---
