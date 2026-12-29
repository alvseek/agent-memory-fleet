# Load Fleet

Load the project's fleet roster (who's who) and surface the fleet commands. Read-only: it tells you which teammates you can consult or hand off to, and which commands do that. Reach for it when a task needs another agent's expertise and you are not already holding the roster.

## Arguments

`$ARGUMENTS`

- `/load-fleet [project-name]` → Load the roster for the given project
- `/load-fleet` → Auto-detect the project from the git repo (or cwd)

If no arguments provided, auto-detect from `git rev-parse --show-toplevel` (basename) or the cwd.

---

## Layer access

A handoff to another layer resolves through that layer's access declaration, which the caller reads.

- `[CORE-ACCESS]` / `[CORE-MCP-URL]`: how the memory core (`munnin`) is reached. A consult uses it to awaken a teammate.
- `[PROJECT-ACCESS]` / `[PROJECT-MCP-URL]`: how the coding overlay (`hermod`) is reached. A consult uses it to give a spawned teammate the coding awakening.
- `[FLEET-ACCESS]` / `[FLEET-MCP-URL]`: how this fleet (`einherjar`) is reached. Its procedures are served as prompts and through `read_procedure`; nothing is installed locally.

## Procedure

### Step 1: Resolve Project Name

Auto-detect from `git rev-parse --show-toplevel` (basename) or use the provided argument.

### Step 2: Read the Roster

Call `list_shared_context(project="<project>")` and find the row whose `theme` is `fleet-agents`.

- **Absent**: report *"No fleet for this project yet. Use `/setup-fleet` to define one."* and stop.
- **Present**: read its body with `get_memory(uuid)`. That body is the roster table.

There is no file to fall back to. The roster has one home, the project's context, and an absent row means the project has no fleet.

### Step 3: Report

Report the roster and the fleet commands:

- **Roster**: each teammate on the project's fleet (domain, specialty, when to consult, and the model when one is named).
- **Commands**:
  - `einherjar ask [Name|SessionRef] --prompt ... --theme ...` - blocking consultation with a teammate
  - `/delegate-agent [Name|SessionRef]` - a blocking ask/spawn inside the platform's completion-aware background task, with blocking fallback
  - `einherjar spawn --prompt ...` - a fresh anonymous blocking session with no fleet awakening
  - `/dispatch-plan plan.md rules.md` - supervise an approved plan on the selected model until completion or a human gate
  - `einherjar sessions [--status active|completed|failed]` - the consults this machine has recorded, and how each ended
  - `einherjar wrap-up <ref>` - let a teammate save its memory now; no commit or push
  - `/close-worker <ref>` - let a teammate commit and push its own work, save its memory and close
  - `/setup-fleet` - the served prompt that defines the team (once per project)

Running one of those needs two things on the machine: `einherjar` on `PATH`, installed from the wheel this server serves as `resource://client/install` (or `read_resource("client-install")`) reports, and a sign-in from `einherjar login`.

The procedures are served by Einherjar: `/ask-agent` is a prompt on that server, and an agent can also fetch it with `read_procedure("ask-agent")`. This procedure reads the roster only; active sessions are the registry's business and are not part of it.

Omitting a target in ask-agent or delegate-agent selects anonymous spawn, not an identity question. The CLI has no detached execution mode: use the platform task facility for notification-safe parallel work. Existing old clients on other machines retain their old commands until explicitly upgraded.

---
