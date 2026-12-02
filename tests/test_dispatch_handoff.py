"""Dispatch contracts survive compilation; these checks do not run a worker."""

from pathlib import Path

import pytest
from test_compile_procedures import cc

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(params=["authored", "compiled"])
def procedures(request, tmp_path):
    names = ("dispatch-plan", "ask-agent")
    if request.param == "authored":
        return {
            name: (ROOT / "procedures" / f"{name}.md").read_text(encoding="utf-8") for name in names
        }
    reports = cc.compile_all(ROOT, tmp_path, verbose=False)
    return {r.name: r.out_path.read_text(encoding="utf-8") for r in reports if r.name in names}


@pytest.fixture
def procedure(procedures):
    return procedures["dispatch-plan"]


def test_plan_wizard_and_implementation_procedure_are_loaded(procedure):
    assert "plan's originating wizard procedure" in procedure
    assert "coding layer's `implement-plan` procedure" in procedure
    assert "including its context loading" in procedure
    assert "instructions below add delegation; they do not replace that procedure" in procedure


def test_ask_agent_owns_worker_launches(procedure):
    assert "fleet's `ask-agent` procedure" in procedure
    assert "otherwise use an anonymous worker" in procedure
    assert "Handle simple fixes yourself" in procedure


def test_unfinished_work_uses_the_cli_context_reading(procedure):
    for phrase in (
        "If the assignment is unfinished, resume the same worker unless",
        "the CLI's `context:` line recommends a fresh session",
        "start a fresh session through `ask-agent` with the selected model, effort and identity",
        "the remaining assignment and a short handoff of verified progress",
        "Use the completion reading directly",
        "An absent or unknown reading keeps the same-worker default",
        "any further context lookup is optional",
    ):
        assert phrase in procedure


def test_assignment_keeps_only_relevant_context(procedure):
    assert "execute the assigned phase or step" in procedure
    assert "only necessary context absent from the plan" in procedure
    assert "Include applicable implementation rules" in procedure
    assert "Do not invent a custom command or rewrite the implementation procedure" in procedure


def test_delegation_rules_do_not_recursively_propagate(procedure):
    assert "Apply rules about how you delegate yourself" in procedure
    assert "Do not pass them on as instructions for the worker to delegate again" in procedure
    assert (
        "Further delegation requires an explicit instruction permitting it for that worker"
        in procedure
    )


def test_warming_is_a_dispatch_option_for_all_worker_turns(procedures):
    dispatch = procedures["dispatch-plan"]
    assert "[--no-warm-parent]" in dispatch
    assert "including resumed worker turns" in dispatch
    assert "Unless `--no-warm-parent` applies" in dispatch
    assert "every named start, anonymous spawn, and worker resume" in dispatch
    assert "outside the worker prompt" in dispatch


def test_effort_is_a_dispatch_option_for_every_worker_turn(procedures):
    dispatch = procedures["dispatch-plan"]
    assert '[--effort "<level>"]' in dispatch
    assert "Claude Code effort level for delegated work" in dispatch
    assert (
        "Carry `--effort` through `ask-agent` on every named start, anonymous spawn, "
        "and worker resume"
    ) in dispatch
    # Losing the level on a resume silently changes which worker the dispatch is continuing.
    assert "falls back to Claude Code's own default" in dispatch


def test_only_the_selected_client_command_receives_the_supported_flag(procedures):
    ask = procedures["ask-agent"]
    for phrase in (
        "Ordinary consults do not request warming",
        "`--model` still selects the worker",
        "`einherjar ask --help` for a named start or resume",
        "`einherjar spawn --help` for an anonymous start",
        "only if that help lists the flag",
        "run the ordinary command once",
        "Never retry a launched worker to remove the flag",
        "Keep the request and parent metadata out of the worker prompt",
    ):
        assert phrase in ask
