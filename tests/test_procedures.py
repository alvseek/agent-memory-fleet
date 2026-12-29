"""Authored workflow contracts; prose checks are not runtime verification."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PROCEDURES = ROOT / "procedures"
EXPECTED = {
    "ask-agent",
    "close-worker",
    "delegate-agent",
    "dispatch-plan",
    "load-fleet",
    "setup-fleet",
    "shared-worker",
    "spawn",
}
CLIENT_PROCEDURES = ["ask-agent", "delegate-agent", "spawn", "dispatch-plan"]


def text(name: str) -> str:
    return (PROCEDURES / f"{name}.md").read_text(encoding="utf-8")


def test_served_set() -> None:
    assert {p.stem for p in PROCEDURES.glob("*.md")} == EXPECTED


@pytest.mark.parametrize("name", ["ask-agent", "delegate-agent", "spawn"])
def test_install_and_registry_contract(name: str) -> None:
    body = text(name)
    for phrase in (
        "resource://client/install",
        'read_resource("client-install")',
        "uv tool install --force",
        "consent",
        "refresh",
        "tracking",
    ):
        assert phrase in body
    assert "git+https://" not in body
    assert "uv tool install einherjar" not in body


@pytest.mark.parametrize("name", ["delegate-agent", "spawn"])
def test_notification_is_platform_owned(name: str) -> None:
    body = text(name)
    for phrase in ("blocking", "OpenCode", "Claude Code", "completion", "timeout", "poll"):
        assert phrase in body
    assert "sleep" in body
    assert "overlapping turns" in body
    assert "closed" in body or "closing" in body or "closure" in body


@pytest.mark.parametrize("name", ["ask-agent", "delegate-agent"])
def test_no_target_is_anonymous_not_an_identity_question(name: str) -> None:
    body = text(name)
    assert "spawn" in body
    assert "no awakening" in body or "without an identity or awakening" in body
    assert "Which agent do you want" not in body
    assert "SessionRef" in body


def test_effort_reaches_the_procedures_that_set_it() -> None:
    """The flag is unreachable if only the binary knows it: these procedures are the entry point."""
    ask = text("ask-agent")
    assert "--effort <level>" in ask
    assert "Carry a requested model and effort on each resume" in ask
    # An older client that lacks the flag must stop the start, not silently drop the level:
    # dropping warming costs a cache miss, dropping effort changes what the worker does.
    assert "do not start the worker without the level" in ask

    delegate = text("delegate-agent")
    assert "--effort <level>" in delegate
    assert "effort level that was asked for" in delegate

    dispatch = text("dispatch-plan")
    assert '--effort "<level>"' in dispatch
    assert "named start, anonymous spawn, and worker resume" in dispatch


@pytest.mark.parametrize("name", ["ask-agent", "delegate-agent", "spawn"])
def test_a_worker_definition_reaches_the_start_and_every_resume(name: str) -> None:
    """A resume without the definition would turn a lean worker into a full session."""
    body = text(name)
    starts = [line for line in body.splitlines() if "einherjar spawn --prompt" in line]
    resumes = [line for line in body.splitlines() if line.startswith("einherjar ask ")]
    assert starts and all("[--worker <file>]" in line for line in starts)
    assert resumes and all("[--worker <file>]" in line for line in resumes)


def test_spawn_is_anonymous_and_resumable() -> None:
    body = text("spawn")
    for phrase in (
        "no fleet agent name",
        "no awakening",
        "no fleet identity",
        "einherjar ask <SessionRef>",
        "not a memory wrap-up",
        "not that anything was remembered",
    ):
        assert phrase in body
    assert "awaken as" not in body.lower()
    for heading in ("## Theme", "## Context", "## Request", "## Expected Output"):
        assert heading in body


@pytest.mark.parametrize("name", ["ask-agent", "delegate-agent", "spawn"])
def test_prompt_file_and_explicit_model_contract(name: str) -> None:
    body = text(name)
    assert "single-line" in body
    assert "truncat" in body
    assert "model" in body
    assert "unmapped" in body or "unresolved" in body


def test_dispatch_inputs_and_precedence() -> None:
    body = text("dispatch-plan")
    for phrase in (
        "--plan",
        "--rules",
        "--agent",
        "--model",
        "override any argument except `--plan`",
        "Resolve missing or conflicting instructions",
    ):
        assert phrase in body


def test_an_open_worker_is_explained_once_and_linked() -> None:
    title = "What an open worker can answer"
    assert text("ask-agent").count(f"### {title}") == 1
    for name in ("spawn", "delegate-agent", "shared-worker"):
        assert title in text(name)
    for command in ("allow", "deny", "ask-user", "stop", "wait", "read"):
        assert f"einherjar {command} <SessionRef>" in text("ask-agent")


def test_waiting_and_recovery_guidance_is_owned_by_ask_agent() -> None:
    ask = text("ask-agent")
    assert "Waiting is not a task deadline" in ask
    assert "moving it to the background does not necessarily remove its time limit" in ask
    assert "Do not impose a short shell timeout merely because it is the default" in ask
    assert "a killed Einherjar process or timed-out wait request" in ask
    assert "recover its result before sending another turn" in ask
    assert "independent of the shell timeout" in ask
    delegate = text("delegate-agent")
    assert "Follow `ask-agent` Step 3's waiting guidance" in delegate
    assert "follow `ask-agent` Step 4's recovery guidance before sending another turn" in delegate


def test_dispatch_context_and_focused_handoff() -> None:
    body = text("dispatch-plan")
    for phrase in (
        "Load and follow the coding layer's `implement-plan` procedure",
        "plan's originating wizard procedure",
        "implement-plan",
        "fleet's `ask-agent` procedure",
        "otherwise use an anonymous worker",
        "Handle simple fixes yourself",
        "only necessary context absent from the plan",
        "Do not invent a custom command or rewrite the implementation procedure",
    ):
        assert phrase in body


def test_dispatch_supervision_and_human_gates() -> None:
    body = text("dispatch-plan")
    for phrase in (
        "check the plan's execution log before continuing",
        "verification evidence",
        "explicit human gates",
        "costly to reverse",
        "Completion does not authorize release, merge or archive",
        "Do not overlap work on the same files or edit files a worker is changing",
    ):
        assert phrase in body


@pytest.mark.parametrize("name", CLIENT_PROCEDURES)
def test_procedures_never_prescribe_removed_cli_launches(name: str) -> None:
    # Mentioning a removed form in migration prose is fine; emitting a command is not.
    lines = text(name).splitlines()
    commands = [line.strip() for line in lines if line.strip().startswith("einherjar ")]
    assert not any(line.startswith("einherjar delegate ") for line in commands)
    assert not any(
        line.startswith("einherjar spawn ") and "--background" in line for line in commands
    )


def test_historical_results_are_not_live_completion() -> None:
    for name in ["ask-agent", "delegate-agent", "spawn"]:
        body = text(name)
        assert "historical" in body
        assert "current command result" in body or "current turn" in body


def test_readme_and_load_fleet_offer_dispatch() -> None:
    for body in (text("load-fleet"), (ROOT / "README.md").read_text(encoding="utf-8")):
        assert "dispatch-plan" in body
        assert "einherjar delegate ..." not in body
        assert "spawn --prompt ... [--background]" not in body


@pytest.mark.parametrize("name", ["ask-agent", "spawn"])
def test_alias_documentation_handles_powershell_dotted_keys(name: str) -> None:
    body = text(name)
    assert "hyphens" in body
    assert "dots" in body
    assert "${env:EINHERJAR_MODEL_DEEPSEEK_V4.1_FLASH}" in body
